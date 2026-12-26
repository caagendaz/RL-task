#!/usr/bin/env python3
"""build.py <data_dir> <key.json> [local_dir]   five films from Zenodo 7260137 as PNG frames, each with a longer gap between frames, with the start and end cells, and the
ancestor that the published human-corrected tracks give for every listed end cell. local_dir holds files that are already downloaded."""
import io, json, os, random, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as nd
URL, SIZE = 'https://zenodo.org/api/records/7260137/files/ctc_format.zip/content', 2244995409
A0, B0 = 480, 680   # first and last minute, the same in every film
FILMS = {'film_1': ('00', 2), 'film_2': ('03', 5), 'film_3': ('01', 10), 'film_4': ('04', 20), 'film_5': ('02', 40)}   # archive folder, minutes between frames
if os.environ.get('ALL'): FILMS = {k: (s, int(os.environ['ALL'])) for k, (s, _) in FILMS.items()}   # for calibration: one gap for all films
EDGE = 30   # end cells whose centre is this close to the image edge are not listed: the chamber wall makes them hard to see


class Remote(io.RawIOBase):
    """the archive is 2.2 GB, so read only the byte ranges that are needed"""
    p = 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.p
    def seek(self, o, w=0): self.p = [0, self.p, SIZE][w] + o; return self.p
    def readinto(self, b):
        n = min(len(b), SIZE - self.p)
        if n <= 0: return 0
        for k in range(8):
            try: d = urllib.request.urlopen(urllib.request.Request(URL, headers={'Range': f'bytes={self.p}-{self.p + n - 1}'}), timeout=60).read(); break
            except OSError:
                if k == 7: raise
                time.sleep(2 ** k)
        b[:len(d)] = d; self.p += len(d); return len(d)


def fetch(names, local):
    def job(k):
        z = zipfile.ZipFile(io.BufferedReader(Remote(), 1 << 20)); got = {}   # zipfile checks the CRC of every file
        for n in sorted(names[k::4], key=lambda n: z.getinfo(n).header_offset): got[n] = z.read(n)
        return got
    if local: return {n: open(f'{local}/{n}', 'rb').read() for n in names}
    raw = {}
    with ThreadPoolExecutor(4) as ex: [raw.update(g) for g in ex.map(job, range(4))]
    return raw


def main(out, key, local=None):
    ans, rng = {}, random.Random(3)
    for film, (s, gap) in FILMS.items():
        A, B = A0, B0; ts = range(A, B + 1, gap)
        os.makedirs(f'{out}/{film}', exist_ok=True); track = lambda t: f'{s}_GT/TRA/man_track{t:04d}.tif'
        raw = fetch([f'{s}/t{t:04d}.tif' for t in ts] + [track(A), track(B), f'{s}_GT/TRA/man_track.txt'], local)
        for t in ts: Image.fromarray(tifffile.imread(io.BytesIO(raw[f'{s}/t{t:04d}.tif']))).save(f'{out}/{film}/minute_{t - A:03d}.png')
        par = {int(r[0]): (int(r[1]), int(r[3])) for r in (l.split() for l in raw[f'{s}_GT/TRA/man_track.txt'].decode().splitlines())}
        def root(c):
            while par[c][0] > A and par[c][1]: c = par[c][1]
            return c if par[c][0] <= A else None
        tab = {}
        for t, tag, name in ((A, 'S', 'start_cells'), (B, 'E', 'end_cells')):
            g = tifffile.imread(io.BytesIO(raw[track(t)])).astype(int); ids = [int(i) for i in np.unique(g)[1:]]; h, w = g.shape
            if tag == 'E':
                mid = dict(zip(ids, nd.center_of_mass(g > 0, g, ids))); ids = [i for i in ids if EDGE < mid[i][0] < h - EDGE and EDGE < mid[i][1] < w - EDGE and root(i)]
            rng.shuffle(ids); tab[tag] = {i: f'{tag}{k}' for k, i in enumerate(ids, 1)}
            with open(f'{out}/{film}/{name}.csv', 'w') as f:
                f.write('cell,x,y\n')
                for i, c in tab[tag].items():   # the point deepest inside the cell
                    y0, x0 = (max(v.min() - 1, 0) for v in np.nonzero(g == i)); d = nd.distance_transform_edt(np.pad(g[y0:y0 + 120, x0:x0 + 120] == i, 1))[1:-1, 1:-1]
                    y, x = np.unravel_index(d.argmax(), d.shape); f.write(f'{c},{x + x0},{y + y0}\n')
        ans[film] = {e: tab['S'][root(i)] for i, e in tab['E'].items()}; print(film, len(ts), 'frames', len(tab['S']), 'start cells', len(tab['E']), 'end cells')
    json.dump(ans, open(key, 'w'), separators=(',', ':'))


if __name__ == '__main__': main(*sys.argv[1:4])
