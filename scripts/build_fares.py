#!/usr/bin/env python3
"""Pair fares for Pune suburban (Pune Junction - Lonavala), Second Class only.

Fare table: Railway Board Commercial Circular 24 of 2025 enclosure, 'Basic fare of ORDINARY SERVICES w.e.f 26.12.2025', Suburban
Second Class, 'Minimum Chargeable fare' column (data/fares/suburban_fare_table_2025-12-26.csv). Suburban tickets carry no reservation fee,
superfast charge or GST (table 'Other charges').

A pair is published ONLY IF its fare is identical for every charged distance in [ceil(d - TOL), ceil(d + TOL)] where d is the OSM track
distance (data/osm_chainage.csv). Pairs whose fare would change inside that band are NOT published (written to
data/fares/unpublished_pairs.csv). Nothing is guessed.
"""
import csv, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = float(os.environ.get('DIST_TOL_KM', '1.5'))
tbl = [(int(r['slab_from_km']), int(r['slab_to_km']), int(r['second_class_min_chargeable_inr'])) for r in csv.DictReader(open(os.path.join(ROOT, 'data/fares/suburban_fare_table_2025-12-26.csv')))]
def fare(km):
    for a, b, f in tbl:
        if a <= km <= b: return f
    raise SystemExit(f'distance {km} km beyond transcribed table (max {tbl[-1][1]})')
ch = {r['station_code']: float(r['osm_km_from_pune']) for r in csv.DictReader(open(os.path.join(ROOT, 'data/osm_chainage.csv')))}
order = [r['station_code'] for r in csv.DictReader(open(os.path.join(ROOT, 'data/stations.csv')))]
pub, unpub = [], []
for i, a in enumerate(order):
    for b in order[i + 1:]:
        d = abs(ch[b] - ch[a]); lo, hi = math.ceil(d - TOL), math.ceil(d + TOL)
        fs = {fare(k) for k in range(max(1, lo), hi + 1)}
        row = [a, b, f'{d:.2f}', max(1, lo), hi]
        (pub if len(fs) == 1 else unpub).append(row + ([fs.pop()] if len(fs) == 1 else [sorted(fs)]))
H = ['from_code', 'to_code', 'osm_km', 'charged_km_band_min', 'charged_km_band_max', 'second_class_fare_inr']
for name, rows in (('second_class_pairs.csv', pub), ('unpublished_pairs.csv', unpub)):
    with open(os.path.join(ROOT, 'data/fares', name), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(H if name.startswith('second') else H[:-1] + ['candidate_fares_inr'])
        for r in rows: w.writerow(r[:-1] + [r[-1] if name.startswith('second') else '|'.join(map(str, r[-1]))])
print('published', len(pub), 'unpublished', len(unpub), 'tol', TOL)
