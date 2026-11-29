#!/usr/bin/env python3
"""Station chainage along the OSM main line (Pune Junction -> Lonavala), read-only use of OSM (c) OpenStreetMap contributors, ODbL 1.0.

Graph = railway=rail ways with no `service` tag and usage != military. Shortest path Pune Junction -> Lonavala; each station node is
projected onto that polyline. Outputs data/osm_chainage.csv and data/shape_pune_lonavala.csv (the routed polyline used for shapes.txt) (km from Pune Junction, 3 d.p.). These are *OSM geometry* distances, NOT
the Indian Railways tariff distances; build_fares.py only publishes a fare where the fare is the same across the whole uncertainty band.
"""
import csv, heapq, json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, 'data/osm/rail_raw.json'))); S = {e['id']: e for e in json.load(open(os.path.join(ROOT, 'data/osm/stations_raw.json')))['elements']}
nodes = {e['id']: (e['lat'], e['lon']) for e in R['elements'] if e['type'] == 'node'}
def hav(a, b):
    p = math.pi / 180; dl = (b[1] - a[1]) * p; dp = (b[0] - a[0]) * p
    h = math.sin(dp / 2) ** 2 + math.cos(a[0] * p) * math.cos(b[0] * p) * math.sin(dl / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))
adj = {}
for e in R['elements']:
    if e['type'] != 'way': continue
    t = e['tags']
    if 'service' in t or t.get('usage') == 'military': continue
    for a, b in zip(e['nodes'], e['nodes'][1:]):
        d = hav(nodes[a], nodes[b]); adj.setdefault(a, []).append((b, d)); adj.setdefault(b, []).append((a, d))
st = list(csv.DictReader(open(os.path.join(ROOT, 'data/stations.csv'))))
def snap(ll): return min(adj, key=lambda n: hav(nodes[n], ll))
ll = {r['station_code']: (S[int(r['osm_node'])]['lat'], S[int(r['osm_node'])]['lon']) for r in st}
src, dst = snap(ll['PUNE']), snap(ll['LNL'])
dist = {src: 0}; prev = {}; pq = [(0, src)]
while pq:
    d, u = heapq.heappop(pq)
    if d > dist[u]: continue
    if u == dst: break
    for v, w in adj[u]:
        if d + w < dist.get(v, 1e18): dist[v] = d + w; prev[v] = u; heapq.heappush(pq, (d + w, v))
path = [dst]
while path[-1] != src: path.append(prev[path[-1]])
path.reverse()
cum = [0.0]
for a, b in zip(path, path[1:]): cum.append(cum[-1] + hav(nodes[a], nodes[b]))
def project(p):
    best = (1e18, 0)
    for i in range(len(path) - 1):
        A, B = nodes[path[i]], nodes[path[i + 1]]
        k = math.cos(math.radians(p[0])) * 111.32
        ax, ay, bx, by, px, py = A[1] * k, A[0] * 110.57, B[1] * k, B[0] * 110.57, p[1] * k, p[0] * 110.57
        dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
        off = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
        if off < best[0]: best = (off, cum[i] + t * (cum[i + 1] - cum[i]))
    return best
out = []
for r in st:
    off, ch = project(ll[r['station_code']]); out.append((r['station_code'], round(ch, 3), round(off * 1000)))
with open(os.path.join(ROOT, 'data/osm_chainage.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['station_code', 'osm_km_from_pune', 'station_offset_from_track_m'])
    for o in out: w.writerow(o)
with open(os.path.join(ROOT, 'data/shape_pune_lonavala.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['seq', 'lat', 'lon', 'km_from_pune'])
    for i, n in enumerate(path): w.writerow([i + 1, f'{nodes[n][0]:.6f}', f'{nodes[n][1]:.6f}', f'{cum[i]:.3f}'])
for o in out: print(*o)
print('shape points', len(path), 'length km', round(cum[-1], 3))
