#!/usr/bin/env python3
"""Assemble the Pune Suburban Rail GTFS feed (static + GTFS Fares v2) from data/.

Inputs: data/stations.csv, data/osm/stations_raw.json (stop coordinates, OSM), data/fares/pair_fares.csv.
data/timetables/{trips,stop_times,calendar}.csv (Central Railway time table w.e.f. 01.01.2026), data/shape_pune_lonavala.csv, data/osm_chainage.csv.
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
wr('routes.txt', ['route_id', 'agency_id', 'route_short_name', 'route_long_name', 'route_type'],
   [['PUNE_LNL', 'CR', 'Pune-Lonavla', 'Pune Junction - Lonavala (suburban EMU, all stations)', 2]])
wr('networks.txt', ['network_id', 'network_name'], [['pune_suburban', 'Pune Suburban Railway']])
wr('route_networks.txt', ['network_id', 'route_id'], [['pune_suburban', 'PUNE_LNL']])
# Schedule: Central Railway Pune-Lonavla-Pune time table w.e.f. 01.01.2026 (data/timetables/, see SOURCES.md)
ch = {r['station_code']: float(r['osm_km_from_pune']) for r in rd(D('osm_chainage.csv'))}
shape = rd(D('shape_pune_lonavala.csv')); total = float(shape[-1]['km_from_pune'])
trips = rd(D('timetables', 'trips.csv')); stop_times = rd(D('timetables', 'stop_times.csv'))
last_seq = {}
for x in stop_times: last_seq[x['trip_id']] = max(last_seq.get(x['trip_id'], 0), int(x['stop_sequence']))
def sd(x):  # distance along the shape of the trip's direction (km)
    return ch[x['stop_id']] if x['direction_id'] == '0' else total - ch[x['stop_id']]
wr('shapes.txt', ['shape_id', 'shape_pt_sequence', 'shape_pt_lat', 'shape_pt_lon', 'shape_dist_traveled'],
   [['shp_up', r['seq'], r['lat'], r['lon'], r['km_from_pune']] for r in shape] +
   [['shp_down', i + 1, r['lat'], r['lon'], f"{total - float(r['km_from_pune']):.3f}"] for i, r in enumerate(reversed(shape))])
wr('trips.txt', ['route_id', 'service_id', 'trip_id', 'trip_headsign', 'trip_short_name', 'direction_id', 'shape_id'],
   [[t['route_id'], t['service_id'], t['trip_id'], t['trip_headsign'], t['trip_id'], t['direction_id'], 'shp_up' if t['direction_id'] == '0' else 'shp_down'] for t in trips])
wr('stop_times.txt', ['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence', 'pickup_type', 'drop_off_type', 'shape_dist_traveled', 'timepoint'],
   [[x['trip_id'], x['arrival_time'], x['departure_time'], x['stop_id'], x['stop_sequence'],
     1 if int(x['stop_sequence']) == last_seq[x['trip_id']] else 0, 1 if x['stop_sequence'] == '1' else 0, f'{sd(x):.3f}', x['timepoint']] for x in stop_times])
DAYS = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
wr('calendar.txt', ['service_id'] + list(DAYS) + ['start_date', 'end_date'],
   [[c['service_id']] + [c[d] for d in DAYS] + [START, END] for c in rd(D('timetables', 'calendar.csv'))])

# --- GTFS Fares v2: Second Class and First Class, adult single journey (computed, see docs/fares.md) ---
pairs = rd(D('fares', 'pair_fares.csv'))
CLS = {'second': 'Second class', 'first': 'First class'}
prods = sorted({(c, int(p[c])) for p in pairs for c in CLS})
wr('rider_categories.txt', ['rider_category_id', 'rider_category_name', 'is_default_fare_category', 'eligibility_url'], [['adult', 'Adult', 1, '']])
MEDIA = [('paper_ticket', 'Journey ticket (booking office or ATVM)', 1), ('railone_app', 'RailOne app', 4)]  # as in Mumbai-Suburban-Rail-GTFS; RailOne replaced UTS on Mobile on 1 Mar 2026
wr('fare_media.txt', ['fare_media_id', 'fare_media_name', 'fare_media_type'], [[m, n, t] for m, n, t in MEDIA])
wr('fare_products.txt', ['fare_product_id', 'fare_product_name', 'rider_category_id', 'fare_media_id', 'amount', 'currency'],
   [[f'sj_{c}_{a}', f'{CLS[c]} single journey \u20b9{a}', 'adult', m, f'{a:.2f}', 'INR'] for c, a in prods for m, _, _ in MEDIA])
wr('areas.txt', ['area_id', 'area_name'], [[r['station_code'], r['stop_name']] for r in st])
wr('stop_areas.txt', ['area_id', 'stop_id'], [[r['station_code'], r['station_code']] for r in st])
legs = [['pune_suburban', p['from_code'], p['to_code'], f"sj_{c}_{int(p[c])}"] for p in pairs for c in CLS]
wr('fare_leg_rules.txt', ['network_id', 'from_area_id', 'to_area_id', 'fare_product_id'], legs)
# A journey that changes trains (e.g. Shivajinagar short -> through train) is one ticket priced on the whole route: join consecutive legs
# on the same network into one effective fare leg (the Mumbai feed's approach; no fare_transfer_rules, which would add a second fare).
wr('fare_leg_join_rules.txt', ['from_network_id', 'to_network_id'], [['pune_suburban', 'pune_suburban']])

wr('feed_info.txt', ['feed_publisher_name', 'feed_publisher_url', 'feed_lang', 'feed_start_date', 'feed_end_date', 'feed_version', 'feed_contact_url'],
   [['TracksideTransport (community-maintained, unofficial)',
     REPO, 'en', START, END, VERSION, REPO]])
wr('attributions.txt', ['attribution_id', 'organization_name', 'is_producer', 'is_operator', 'is_authority', 'attribution_url'],
   [['osm', '(c) OpenStreetMap contributors, ODbL 1.0 (stop coordinates, shapes.txt; fare distance bands)', 1, 0, 0, 'https://www.openstreetmap.org/copyright'],
    ['cr', 'Central Railway (operator); timetable: Pune-Lonavla-Pune Time Table w.e.f. 01.01.2026 (Central Railway portal); fare table per Railway Board Commercial Circular 24 of 2025 and TAG 2026, Ministry of Railways, Government of India', 0, 1, 1, 'https://cr.indianrailways.gov.in/'],
    ['ttx', 'TracksideTransport (community-maintained, unofficial)', 1, 0, 0, REPO]])
zp = os.path.join(REL, 'pune-suburban-rail-gtfs.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in sorted(os.listdir(OUT)):
        if n.endswith('.txt'): z.write(os.path.join(OUT, n), n)
print('wrote', zp, sorted(os.listdir(OUT)), 'products', len(prods) * len(MEDIA), 'legs', len(legs))
