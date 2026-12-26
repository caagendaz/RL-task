#!/usr/bin/env python3
"""ours.py <data_dir> <key.json> <out.json> [jobs]   ../colony-pics/solve_pictures.py for any spacing of the pictures; saves the answers of each of the five settings and of their vote"""
import glob, json, os, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'colony-pics'))
import solve_pictures as sp

link = sp.link
def trace(job):
    d, S, LP = job; m = [int(p[-7:-4]) for p in sorted(glob.glob(f'{d}/minute_*.png'))]; gaps = iter([b - a for a, b in zip(m, m[1:])])

    def step(a, b, gap, lp, prev=None):
        g = next(gaps)
        if prev is not None and g != step.last: prev = (prev[0], prev[1] * (g / step.last))   # the last motion, stretched to the new gap
        step.last = g; return link(a, b, g, lp, prev=prev)
    step.last = None; sp.link = step
    return sp.trace((d, S, LP))


if __name__ == '__main__':
    F = sorted(glob.glob(f'{sys.argv[1]}/film_*')); key = json.load(open(sys.argv[2])); n = int(sys.argv[4]) if len(sys.argv) > 4 else 4; P = [sorted(glob.glob(f'{d}/minute_*.png')) for d in F]
    with ProcessPoolExecutor(n) as ex:
        S = iter(list(ex.map(sp.outline, [p for q in P for p in q]))); S = [[next(S) for _ in q] for q in P]; T = list(ex.map(trace, [(d, s, LP) for d, s in zip(F, S) for LP in sp.SETTINGS]))
    out = {}
    for i, d in enumerate(F):
        f, V = os.path.basename(d), T[5 * i:5 * i + 5]; V.append({e: Counter(v[e] for v in V if e in v).most_common(1)[0][0] for e in V[0]}); out[f] = V; K = key[f]
        print(f, 'settings', [round(100 * sum(v.get(e) == a for e, a in K.items()) / len(K), 1) for v in V[:5]], 'vote', round(100 * sum(V[5].get(e) == a for e, a in K.items()) / len(K), 1), flush=True)
    json.dump(out, open(sys.argv[3], 'w'))
