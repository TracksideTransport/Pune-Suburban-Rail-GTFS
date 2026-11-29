#!/usr/bin/env python3
"""Turn data/timetables/cr_wtt_2026_cells.csv (see parse_cr_timetable.py) into GTFS-ready trips, stop_times and calendar CSVs.

Source: Central Railway, "Pune-Lonavla-Pune Time Table w.e.f. 01.01.2026" (two PDFs on the CR portal), see data/timetables/SOURCES.md.
Rules (all taken from the printed sheet, nothing inferred):
 - a time cell = the train calls there at that public time (arrival = departure; the sheet gives one time per station);
 - 'thr' (printed 'Thr...') = the train runs through without stopping -> stop omitted;
 - 'x' = the train does not call / does not run there; only allowed outside the train's run (checked);
 - times after midnight roll over to 24:xx.
The sheet carries no running-day information; every train is published as running daily (documented in README).
"""
import csv, os
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = {'Pune Jn.': 'PUNE', 'Shivajinagar': 'SVJR', 'Khadki': 'KK', 'Dapodi': 'DAPD', 'Kasarwadi': 'KSWD', 'Pimpri': 'PMP', 'Chinchwad': 'CCH',
        'Akurdi': 'AKRD', 'Dehu Road': 'DEHR', 'Begdewadi': 'BGWI', 'Ghorawadi': 'GRWD', 'Talegaon': 'TGN', 'Vadgaon': 'VDN', 'Kanhe': 'KNHE',
        'Kamshet': 'KMST', 'Malavli': 'MVL', 'Lonavala': 'LNL'}
NAME = {r['station_code']: r['stop_name'] for r in csv.DictReader(open(os.path.join(ROOT, 'data/stations.csv')))}
cells = defaultdict(list); direction = {}
for r in csv.DictReader(open(os.path.join(ROOT, 'data/timetables/cr_wtt_2026_cells.csv'))):
    cells[r['train_no']].append((int(r['seq']), CODE[r['station_name']], r['cell'])); direction[r['train_no']] = int(r['direction_id'])
trips, sts = [], []
for tn in sorted(cells, key=lambda t: (direction[t], t)):
    seq = sorted(cells[tn]); idx = [i for i, (_, _, c) in enumerate(seq) if c not in ('', 'x')]
    first, last = idx[0], idx[-1]
    assert idx == list(range(first, last + 1)), ('gap in run', tn)
    assert all(c not in ('', 'x', 'thr') for _, _, c in seq[first:last + 1] if c != 'thr'), tn
    assert seq[first][2] not in ('thr',) and seq[last][2] not in ('thr',), tn
    assert all(c in ('', 'x') for _, _, c in seq[:first] + seq[last + 1:]), ('stray marker outside run', tn)
    run = [(st, c) for _, st, c in seq[first:last + 1] if c != 'thr']
    assert all(c not in ('', 'x') for _, c in run), tn
    prev, off, n = -1, 0, 0
    for st, c in run:
        m = int(c[:2]) * 60 + int(c[3:])
        if m + off < prev: off += 1440
        t = m + off; assert t >= prev, (tn, st, c); prev = t; n += 1
        sts.append([tn, f'{t // 60:02d}:{t % 60:02d}:00', st, n, direction[tn]])
    trips.append([tn, direction[tn], run[-1][0]])
with open(os.path.join(ROOT, 'data/timetables/trips.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['route_id', 'service_id', 'trip_id', 'trip_headsign', 'direction_id'])
    for tn, d, last in trips: w.writerow(['PUNE_LNL', 'daily', tn, NAME[last], d])
with open(os.path.join(ROOT, 'data/timetables/stop_times.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence', 'timepoint', 'direction_id'])
    for tn, t, st, n, d in sts: w.writerow([tn, t, t, st, n, 1, d])
with open(os.path.join(ROOT, 'data/timetables/calendar.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['service_id', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'])
    w.writerow(['daily'] + [1] * 7)
print('trips', len(trips), 'stop_times', len(sts))
