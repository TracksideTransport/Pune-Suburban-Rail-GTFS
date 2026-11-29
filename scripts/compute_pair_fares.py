#!/usr/bin/env python3
"""Single-journey fares for EVERY Pune suburban station pair, computed from the official tariff (same method as
TracksideTransport/Mumbai-Suburban-Rail-GTFS docs/fare_method.md, minus the Mumbai-only MUTP and CIDCO surcharges).

  charged km = round(OSM track km + 0.3)                      (data/osm_chainage.csv, OSM shortest path = the single line)
  second     = 'Minimum chargeable fare' of the slab          (Railway Board table; equals round_second(basic), checked below)
  first      = ceil5(first-class basic fare x 1.05 GST)       (Explanatory Note 5.1: all classes except second suburban round UP to the next Rs 5)
  basic fares: Railway Board TAG 2026 / Commercial Circular 24 of 2025, suburban columns, 1-80 km transcribed
Output data/fares/pair_fares.csv (directed pairs; near_slab_edge lists classes whose fare would change with 1 km more or less).
"""
import csv, math, os
from fractions import Fraction as F
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
OFFSET = 0.3
tab = list(csv.DictReader(open(P('data/fares/suburban_fare_table_2025-12-26.csv'))))
def slab(km):
    for r in tab:
        if int(r['slab_from_km']) <= km <= int(r['slab_to_km']): return r
    raise SystemExit(f'{km} km beyond the transcribed table (max {tab[-1]["slab_to_km"]} km)')
def round_second(x):  # Explanatory Note 5.2: last digit 1 or 6 down, 2-4 -> 5, 7-9 -> 10
    q, r = divmod(x, 5); return q * 5 if r <= 1 else (q + 1) * 5
ceil5 = lambda x: int(math.ceil(x / 5)) * 5
for r in tab:  # the table's own minimum chargeable fare must equal the Note 5.2 rounding of the basic fare
    assert round_second(int(r['second_class_basic_inr'])) == int(r['second_class_min_chargeable_inr']), r
def fares(km):
    r = slab(km)
    return {'second': int(r['second_class_min_chargeable_inr']), 'first': ceil5(F(int(r['first_class_basic_inr'])) * F(105, 100))}
ch = {r['station_code']: float(r['osm_km_from_pune']) for r in csv.DictReader(open(P('data/osm_chainage.csv')))}
codes = [r['station_code'] for r in csv.DictReader(open(P('data/stations.csv')))]
out = []
for a in codes:
    for b in codes:
        if a == b: continue
        d = abs(ch[a] - ch[b]); km = max(1, int(d + OFFSET + 0.5)); f = fares(km)
        alt = [fares(k) for k in (km - 1, km + 1) if k >= 1]
        edge = sorted({c for x in alt for c in f if x[c] != f[c]})
        out.append(dict(from_code=a, to_code=b, osm_km=f'{d:.2f}', charged_km=km, second=f['second'], first=f['first'],
                        near_slab_edge=' '.join(edge), source='tariff'))
with open(P('data/fares/pair_fares.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator='\n'); w.writeheader(); w.writerows(out)
print(len(out), 'directed pairs; near a slab edge:', sum(1 for r in out if r['near_slab_edge']))
print('second:', sorted({r['second'] for r in out}), 'first:', sorted({r['first'] for r in out}))
