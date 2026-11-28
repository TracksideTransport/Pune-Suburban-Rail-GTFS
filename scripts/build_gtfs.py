#!/usr/bin/env python3
"""Assemble the Pune Suburban Rail GTFS feed (static + GTFS Fares v2) from data/.

Inputs: data/stations.csv, data/osm/stations_raw.json (stop coordinates, OSM), data/fares/second_class_pairs.csv.
Optional: data/timetables/trips.csv + stop_times.csv (not present in v1: no lawful, current timetable source, see README).
Outputs: gtfs/*.txt and release/pune-suburban-rail-gtfs.zip
"""
import csv, datetime, json, os, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, 'data', *p)
OUT = os.path.join(ROOT, 'gtfs'); os.makedirs(OUT, exist_ok=True)
REL = os.path.join(ROOT, 'release'); os.makedirs(REL, exist_ok=True)
REPO = 'https://github.com/TracksideTransport/Pune-Suburban-Rail-GTFS'
START = os.environ.get('FEED_START', '20261128'); END = os.environ.get('FEED_END', '20271127')
VERSION = os.environ.get('FEED_VERSION', 'ps-' + datetime.date.today().strftime('%Y%m%d'))
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8')))
def wr(name, header, rows):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)

st = rd(D('stations.csv')); osm = {e['id']: e for e in json.load(open(D('osm/stations_raw.json')))['elements']}
wr('agency.txt', ['agency_id', 'agency_name', 'agency_url', 'agency_timezone', 'agency_lang'],
   [['CR', 'Central Railway (Pune Division)', 'https://cr.indianrailways.gov.in/', 'Asia/Kolkata', 'en']])
wr('stops.txt', ['stop_id', 'stop_code', 'stop_name', 'stop_lat', 'stop_lon', 'location_type'],
   [[r['station_code'], r['station_code'], r['stop_name'], f"{osm[int(r['osm_node'])]['lat']:.6f}", f"{osm[int(r['osm_node'])]['lon']:.6f}", 0] for r in st])
wr('routes.txt', ['route_id', 'agency_id', 'route_short_name', 'route_long_name', 'route_type', 'network_id'],
   [['PUNE_LNL', 'CR', 'Pune-Lonavla', 'Pune Junction - Lonavala (suburban EMU, all stations)', 2, 'pune_suburban']])
# Schedule: only if a timetable source has been added (none in v1)
trips = rd(D('timetables', 'trips.csv')) if os.path.exists(D('timetables', 'trips.csv')) else []
stop_times = rd(D('timetables', 'stop_times.csv')) if os.path.exists(D('timetables', 'stop_times.csv')) else []
wr('trips.txt', ['route_id', 'service_id', 'trip_id', 'trip_headsign', 'direction_id'], [[t['route_id'], t['service_id'], t['trip_id'], t['trip_headsign'], t['direction_id']] for t in trips])
wr('stop_times.txt', ['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence', 'timepoint'], [[s['trip_id'], s['arrival_time'], s['departure_time'], s['stop_id'], s['stop_sequence'], s['timepoint']] for s in stop_times])
wr('calendar.txt', ['service_id', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'start_date', 'end_date'],
   [[c['service_id']] + [c[d] for d in ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')] + [START, END] for c in (rd(D('timetables', 'calendar.csv')) if os.path.exists(D('timetables', 'calendar.csv')) else [])])

# --- GTFS Fares v2: Second Class adult only ---
pairs = rd(D('fares', 'second_class_pairs.csv'))
amounts = sorted({int(p['second_class_fare_inr']) for p in pairs})
wr('rider_categories.txt', ['rider_category_id', 'rider_category_name', 'is_default_fare_category'], [['adult', 'Adult', 1]])
wr('fare_products.txt', ['fare_product_id', 'fare_product_name', 'rider_category_id', 'amount', 'currency'],
   [[f'SUB_2ND_{a}', 'Second Class suburban single journey (unreserved)', 'adult', f'{a:.2f}', 'INR'] for a in amounts])
wr('areas.txt', ['area_id', 'area_name'], [[r['station_code'], r['stop_name']] for r in st])
wr('stop_areas.txt', ['area_id', 'stop_id'], [[r['station_code'], r['station_code']] for r in st])
legs = []
for p in pairs:
    for a, b in ((p['from_code'], p['to_code']), (p['to_code'], p['from_code'])):
        legs.append(['pune_suburban', a, b, f"SUB_2ND_{int(p['second_class_fare_inr'])}"])
wr('fare_leg_rules.txt', ['network_id', 'from_area_id', 'to_area_id', 'fare_product_id'], legs)

wr('feed_info.txt', ['feed_publisher_name', 'feed_publisher_url', 'feed_lang', 'feed_start_date', 'feed_end_date', 'feed_version', 'feed_contact_url'],
   [['Pune-Suburban-Rail-GTFS contributors (UNOFFICIAL, not affiliated with Indian Railways, Central Railway, CRIS or IRCTC). Stop locations (c) OpenStreetMap contributors, ODbL 1.0',
     REPO, 'en', START, END, VERSION, REPO]])
wr('attributions.txt', ['attribution_id', 'organization_name', 'is_producer', 'is_operator', 'is_authority', 'attribution_url'],
   [['osm', '(c) OpenStreetMap contributors, ODbL 1.0 (stop coordinates; fare distance bands)', 1, 0, 0, 'https://www.openstreetmap.org/copyright'],
    ['cr', 'Central Railway (operator); fare table per Railway Board Commercial Circular 24 of 2025, Ministry of Railways, Government of India', 0, 1, 1, 'https://cr.indianrailways.gov.in/'],
    ['ttx', 'Pune-Suburban-Rail-GTFS contributors (unofficial compilation)', 1, 0, 0, REPO]])
zp = os.path.join(REL, 'pune-suburban-rail-gtfs.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in sorted(os.listdir(OUT)):
        if n.endswith('.txt'): z.write(os.path.join(OUT, n), n)
print('wrote', zp, sorted(os.listdir(OUT)), 'legs', len(legs))
