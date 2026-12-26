#!/usr/bin/env python3
"""build_crop.py <raw_dir> <data_dir> <key.json> [side|narrow]   EXPERIMENT: strips of the ../colony-pics films that do not hold the centre of the colony, so that
cells drift in from outside the picture and others leave it. raw_dir holds the unpacked files of Zenodo 7260137 (NN/tTTTT.tif, NN_GT/TRA/...); if it is empty, they are fetched.
The key gives the start cell, or "outside" if the family was out of the picture at any picture time."""
import io, json, os, sys
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'colony-pics'))
from build import FILMS, TIMES, SWAPS, EDGE, fetch, points
CENTRE = {'film_1': 515, 'film_2': 555, 'film_3': 350, 'film_4': 575}   # x around which the colony grows; film_3 keeps the right side, the others the left
MIN = 90   # a cell must show at least this many pixels in the strip


def main(raw_dir, out, key, kind='side'):
    d = {'side': 60, 'narrow': 140}[kind]; ans, rng = {}, np.random.default_rng(12); T = list(TIMES)
    for film, s in FILMS.items():
        track = lambda t: f'{s}_GT/TRA/man_track{t:04d}.tif'; names = [f'{s}/t{t:04d}.tif' for t in T] + [track(t) for t in T] + [f'{s}_GT/TRA/man_track.txt']
        raw = fetch(names, raw_dir if os.path.exists(f'{raw_dir}/{names[0]}') else None); rd = lambda n: tifffile.imread(io.BytesIO(raw[n]))
        par = {int(r[0]): (int(r[1]), int(r[3])) for r in (l.split() for l in raw[names[-1]].decode().splitlines())}
        if s in SWAPS: a, b = SWAPS[s]; (ta, pa), (tb, pb) = par[a], par[b]; par[a], par[b] = (ta, pb), (tb, pa)
        win = np.s_[:, CENTRE[film] + d:] if film == 'film_3' else np.s_[:, :CENTRE[film] - d]; os.makedirs(f'{out}/{film}', exist_ok=True); G = []
        for t in T:
            Image.fromarray(rd(f'{s}/t{t:04d}.tif')[win]).save(f'{out}/{film}/minute_{t - T[0]:03d}.png'); g = rd(track(t)).astype(int)[win]
            c = np.bincount(g.ravel()); c[0] = 0; G.append(np.where(c[g] >= MIN, g, 0))
        seen = [set(np.unique(g).tolist()) - {0} for g in G]

        def root(c):
            for k in range(len(T) - 2, -1, -1):
                while par[c][0] > T[k] and par[c][1]: c = par[c][1]
                if c not in seen[k]: return None
            return c
        h, w = G[0].shape; num = lambda ids: dict(zip(ids, (rng.permutation(len(ids)) + 1).tolist())); first = num(sorted(seen[0])); ids = sorted(seen[-1]); mid = nd.center_of_mass(G[-1] > 0, G[-1], ids)
        last = num([i for i, (y, x) in zip(ids, mid) if EDGE < y < h - EDGE and EDGE < x < w - EDGE]); points(G[0], first, 'S', f'{out}/{film}/start_cells.csv'); points(G[-1], last, 'E', f'{out}/{film}/end_cells.csv')
        ans[film] = {f'E{n}': f'S{first[r]}' if (r := root(i)) else 'outside' for i, n in sorted(last.items(), key=lambda v: v[1])}
        print(film, f'{w}x{h}', len(first), 'start', len(last), 'end', round(100 * np.mean([v == 'outside' for v in ans[film].values()]), 1), '% outside')
    json.dump(ans, open(key, 'w'), separators=(',', ':'))


if __name__ == '__main__': main(*sys.argv[1:5])
