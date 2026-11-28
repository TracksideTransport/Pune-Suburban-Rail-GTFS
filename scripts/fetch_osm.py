#!/usr/bin/env python3
"""Read-only OpenStreetMap downloads via the Overpass API (no edits).

Writes data/osm/stations_raw.json (station nodes) and data/osm/rail_raw.json (all railway=rail ways + nodes; filtered in scripts/build_distances.py) for the
Pune Junction - Lonavala corridor. Skips files that exist unless FORCE=1.
Data (c) OpenStreetMap contributors, ODbL 1.0.
"""
import json, os, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENDPOINT = os.environ.get('OVERPASS_URL', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter')
UA = 'Pune-Suburban-Rail-GTFS/0.1 (read-only; github.com/TracksideTransport/Pune-Suburban-Rail-GTFS)'
QUERIES = {
 'stations_raw.json': '[out:json][timeout:180];(nwr["railway"~"^(station|halt)$"]["station"!="subway"]["station"!="light_rail"](18.45,73.35,18.80,73.95);'
                      'nwr["ref"="KK"]["name"="Khadki"](18.55,73.83,18.58,73.86););out center tags;',
 'rail_raw.json': '[out:json][timeout:240];way["railway"="rail"](18.50,73.36,18.80,73.90);out body;>;out skel qt;',
}
for name, q in QUERIES.items():
    path = os.path.join(ROOT, 'data', 'osm', name)
    if os.path.exists(path) and not os.environ.get('FORCE'):
        print('exists, skipping', name); continue
    req = urllib.request.Request(ENDPOINT, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA})
    for attempt in range(3):
        try:
            body = urllib.request.urlopen(req, timeout=300).read(); json.loads(body)
            open(path, 'wb').write(body); print('fetched', name); break
        except Exception as e:
            print('retry', attempt, e); time.sleep(10)
    else:
        raise SystemExit('Overpass failed for ' + name)
