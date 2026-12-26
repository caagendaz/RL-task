#!/usr/bin/env python3
"""build_variant.py <raw_dir> <data_dir> <key.json> <kind>   EXPERIMENT: one change at a time to the ../colony-pics films, to see which one hurts Fable's method more than ours.
  base     as in colony-pics (a check)
  gap25    a picture every 25 minutes          gap30    every 30 minutes, minutes 20 to 200
  missing  as base, without the pictures at 80 and 140 minutes (two steps of 40 minutes)
  half     half the resolution (2 x 2 pixels averaged, written back at the old size)
  noise    camera noise with a spread of 12 grey levels added
raw_dir holds unpacked files of Zenodo 7260137; if it is empty, they are fetched."""
import io, json, os, sys
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'colony-pics'))
from build import FILMS, SWAPS, EDGE, fetch, points
B = list(range(480, 681, 20))
KIND = {'base': B, 'gap25': list(range(480, 681, 25)), 'gap30': list(range(500, 681, 30)), 'missing': [t for t in B if t not in (560, 620)], 'half': B, 'noise': B}


def main(raw_dir, out, key, kind):
    T, ans, rng = KIND[kind], {}, np.random.default_rng(13)
    for film, s in FILMS.items():
        track = lambda t: f'{s}_GT/TRA/man_track{t:04d}.tif'; names = [f'{s}/t{t:04d}.tif' for t in T] + [track(T[0]), track(T[-1]), f'{s}_GT/TRA/man_track.txt']
        raw = fetch(names, raw_dir if all(os.path.exists(f'{raw_dir}/{n}') for n in names) else None); rd = lambda n: tifffile.imread(io.BytesIO(raw[n])); os.makedirs(f'{out}/{film}', exist_ok=True)
        par = {int(r[0]): (int(r[1]), int(r[3])) for r in (l.split() for l in raw[names[-1]].decode().splitlines())}
        if s in SWAPS: a, b = SWAPS[s]; (ta, pa), (tb, pb) = par[a], par[b]; par[a], par[b] = (ta, pb), (tb, pa)
        for t in T:
            a = rd(f'{s}/t{t:04d}.tif').astype(float)
            if kind == 'half': h, w = (v // 2 * 2 for v in a.shape); q = a[:h, :w].reshape(h // 2, 2, w // 2, 2).mean((1, 3)); q = np.kron(q, np.ones((2, 2))); a[:h, :w] = q
            if kind == 'noise': a = a + rng.normal(0, 12, a.shape)
            Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(f'{out}/{film}/minute_{t - T[0]:03d}.png')

        def root(c):
            while par[c][0] > T[0] and par[c][1]: c = par[c][1]
            return c if par[c][0] <= T[0] else None
        A, Z = (rd(track(t)).astype(int) for t in (T[0], T[-1])); h, w = A.shape; num = lambda ids: dict(zip(ids, (rng.permutation(len(ids)) + 1).tolist())); first = num((np.unique(A)[1:]).tolist())
        ids = np.unique(Z)[1:].tolist(); mid = nd.center_of_mass(Z > 0, Z, ids); last = num([i for i, (y, x) in zip(ids, mid) if EDGE < y < h - EDGE and EDGE < x < w - EDGE and root(i) in first])
        points(A, first, 'S', f'{out}/{film}/start_cells.csv'); points(Z, last, 'E', f'{out}/{film}/end_cells.csv'); ans[film] = {f'E{n}': f'S{first[root(i)]}' for i, n in sorted(last.items(), key=lambda v: v[1])}
        print(kind, film, len(T), 'pictures', len(first), 'start', len(last), 'end', flush=True)
    json.dump(ans, open(key, 'w'), separators=(',', ':'))


if __name__ == '__main__': main(*sys.argv[1:5])
