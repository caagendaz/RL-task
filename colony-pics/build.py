#!/usr/bin/env python3
"""build.py <data_dir> <outline_dir> <key.json> [local_dir]   data_dir gets four films from Zenodo 7260137 with a picture every 20 minutes and a point in each start and
end cell. outline_dir gets the published human-corrected outlines, which only the self-test uses; they are never shown to the solver. The key is the ancestor in the published tracks."""
import io, json, os, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as nd
URL, SIZE = 'https://zenodo.org/api/records/7260137/files/ctc_format.zip/content', 2244995409
FILMS = {'film_1': '00', 'film_2': '01', 'film_3': '03', 'film_4': '04'}   # archive folders
TIMES = range(480, 681, 20)
SWAPS = {'01': (2143, 4279), '03': (4040, 4063), '04': (1602, 4278)}   # pairs of tracks whose parents are exchanged: in the dense film each daughter pair was given to the neighbour's division
EDGE = 30   # end cells whose centre is this close to the image edge are not listed: their outlines can be cut off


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


def points(g, names, tag, path):
    with open(path, 'w') as f:
        f.write('cell,x,y\n')
        for i, n in sorted(names.items(), key=lambda v: v[1]):   # the point deepest inside the cell
            y0, x0 = (max(v.min() - 1, 0) for v in np.nonzero(g == i)); d = nd.distance_transform_edt(np.pad(g[y0:y0 + 120, x0:x0 + 120] == i, 1))[1:-1, 1:-1]
            y, x = np.unravel_index(d.argmax(), d.shape); f.write(f'{tag}{n},{x + x0},{y + y0}\n')


def main(out, ref, key, local=None):
    ans, rng = {}, np.random.default_rng(11); A = TIMES[0]
    for film, s in FILMS.items():
        os.makedirs(f'{out}/{film}', exist_ok=True); os.makedirs(f'{ref}/{film}', exist_ok=True); track = lambda t: f'{s}_GT/TRA/man_track{t:04d}.tif'
        raw = fetch([f'{s}/t{t:04d}.tif' for t in TIMES] + [track(t) for t in TIMES] + [f'{s}_GT/TRA/man_track.txt'], local)
        par = {int(r[0]): (int(r[1]), int(r[3])) for r in (l.split() for l in raw[f'{s}_GT/TRA/man_track.txt'].decode().splitlines())}
        if s in SWAPS: a, b = SWAPS[s]; (ta, pa), (tb, pb) = par[a], par[b]; par[a], par[b] = (ta, pb), (tb, pa)
        def root(c):
            while par[c][0] > A and par[c][1]: c = par[c][1]
            return c if par[c][0] <= A else None
        for t in TIMES:
            Image.fromarray(tifffile.imread(io.BytesIO(raw[f'{s}/t{t:04d}.tif']))).save(f'{out}/{film}/minute_{t - A:03d}.png')
            g = tifffile.imread(io.BytesIO(raw[track(t)])).astype(int); ids = np.unique(g)[1:]; new = np.zeros(g.max() + 1, np.uint16); new[ids] = rng.permutation(len(ids)) + 1   # numbers say nothing about the family
            Image.fromarray(new[g]).save(f'{ref}/{film}/cells_{t - A:03d}.png')
            if t == A: first = {int(i): int(new[i]) for i in ids}; points(g, first, 'S', f'{out}/{film}/start_cells.csv')
        h, w = g.shape; mid = dict(zip(ids, nd.center_of_mass(g > 0, g, ids))); ok = [int(i) for i in ids if EDGE < mid[i][0] < h - EDGE and EDGE < mid[i][1] < w - EDGE and root(i)]
        ans[film] = {str(n): first[root(i)] for n, i in sorted((int(new[i]), i) for i in ok)}; open(f'{ref}/{film}/end_cells.csv', 'w').write('cell\n' + ''.join(f'{n}\n' for n in ans[film])); points(g, {i: int(new[i]) for i in ok}, 'E', f'{out}/{film}/end_cells.csv')
        ans[film] = {f'E{e}': f'S{a}' for e, a in ans[film].items()}
        print(film, len(first), 'start cells', len(ok), 'end cells')
    json.dump(ans, open(key, 'w'), separators=(',', ':'))


if __name__ == '__main__': main(*sys.argv[1:5])
