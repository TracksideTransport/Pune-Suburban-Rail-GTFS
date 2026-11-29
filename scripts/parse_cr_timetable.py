#!/usr/bin/env python3
"""Parse the Central Railway "Pune-Lonavla-Pune Time Table w.e.f. 01.01.2026" (two PDF printouts of a Google Sheet) into a CSV.

Input: `pdftotext -bbox` HTML of the two PDFs (see data/timetables/SOURCES.md for URLs). Usage:
    python3 scripts/parse_cr_timetable.py PUNE-LNL.bbox.html LNL-PUNE.bbox.html
Output: data/timetables/cr_wtt_2026_cells.csv  (train_no, direction, seq, station_name, cell)
  cell = HH.MM public time | x (train does not call / not run) | thr (printed 'Thr...' = runs through without stopping)
Each sheet cell holds ONE public time (departure; the arrival time at the train's last station, as the sheet title is 'PUBLIC DEPARTURE TIME').
"""
import csv, os, re, sys
from html import unescape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
def words(path):
    return [(float(a), float(b), float(c), float(d), unescape(t)) for a, b, c, d, t in W.findall(open(path, encoding='utf-8').read())]
out = []
for path, direction in zip(sys.argv[1:3], (0, 1)):
    ws = words(path)
    heads = sorted([w for w in ws if w[4] == 'Train' and w[0] < 120], key=lambda w: w[1])
    assert len(heads) == 2, heads
    for bi, h in enumerate(heads):
        y0 = h[1]; y1 = heads[bi + 1][1] - 20 if bi + 1 < len(heads) else 1e9
        blk = [w for w in ws if y0 <= w[1] < y1]
        trains = sorted([w for w in blk if re.fullmatch(r'99\d{3}', w[4]) and abs(w[1] - y0) < 3], key=lambda w: w[0])
        cx = [(w[0] + w[2]) / 2 for w in trains]
        # station labels: words left of the 'A:/D:' column
        lab = {}
        for w in blk:
            if w[0] < 120 and w[1] > y0 + 20 and w[4] not in ('Train', 'No.'):
                lab.setdefault(round(w[1]), []).append(w)
        rows = sorted((sorted(v)[0][1], ' '.join(x[4] for x in sorted(v))) for v in lab.values())
        names = [n for _, n in rows]; ly = [y for y, _ in rows]
        cells = {}
        for w in blk:
            if w[0] < 170 and w[0] < cx[0] - 25: continue
            t = w[4].strip()
            if t in ('PTT', 'A:', 'D:', 'PUBLIC', 'DEPARTURE', 'TIME') or t.startswith('(') or re.fullmatch(r'\.+', t) or re.fullmatch(r'99\d{3}', t) and abs(w[1] - y0) < 3: continue
            if w[1] < ly[0] - 12: continue
            xc = (w[0] + w[2]) / 2
            ci = min(range(len(cx)), key=lambda i: abs(cx[i] - xc))
            if abs(cx[ci] - xc) > 14: continue
            # row: label y is the cell's bottom line; cell content lies within [label_y-19, label_y+3]
            ri = min(range(len(ly)), key=lambda i: abs((w[1]) - (ly[i] - 6)))
            if t.lower() in ('x',): v = 'x'
            elif t.lower().startswith('thr'): v = 'thr'
            elif re.fullmatch(r'\d\d\.\d\d', t): v = t
            else: print('UNPARSED', t, w); continue
            assert (ci, ri) not in cells, ('two values in a cell', trains[ci][4], names[ri], cells[(ci, ri)], v)
            cells[(ci, ri)] = v
        order = names if direction == 0 else names
        for ci, tw in enumerate(trains):
            for ri, n in enumerate(names):
                out.append([tw[4], direction, ri + 1, n, cells.get((ci, ri), '')])
        print(os.path.basename(path), 'block', bi, 'trains', len(trains), 'stations', len(names), names[0], '->', names[-1])
with open(os.path.join(ROOT, 'data/timetables/cr_wtt_2026_cells.csv'), 'w', newline='') as f:
    wr = csv.writer(f, lineterminator='\n'); wr.writerow(['train_no', 'direction_id', 'seq', 'station_name', 'cell']); wr.writerows(out)
print('rows', len(out))
