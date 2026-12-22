#!/usr/bin/env python3
"""build.py <data_dir> <human.json>   fetch frames 400 to 600 of film 02 from Zenodo 7260137, write them as PNG with the start and end cells,
and write the ancestor that the published human-corrected tracks give for every end cell."""
import io, json, os, random, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as nd
KEY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'key.json')))
URL, SIZE, A, B = 'https://zenodo.org/api/records/7260137/files/ctc_format.zip/content', 2244995409, 400, 600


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


def main(out, human):
    os.makedirs(out, exist_ok=True); names = [f'02/t{t:04d}.tif' for t in range(A, B + 1)] + [f'02_GT/TRA/man_track{t:04d}.tif' for t in (A, B)] + ['02_GT/TRA/man_track.txt']
    def job(k):
        z = zipfile.ZipFile(io.BufferedReader(Remote(), 1 << 20)); got = {}   # zipfile checks the CRC of every file
        for n in sorted(names[k::4], key=lambda n: z.getinfo(n).header_offset): got[n] = z.read(n)
        return got
    raw = {}
    with ThreadPoolExecutor(4) as ex: [raw.update(g) for g in ex.map(job, range(4))]
    for t in range(A, B + 1): Image.fromarray(tifffile.imread(io.BytesIO(raw[f'02/t{t:04d}.tif']))).save(f'{out}/frame_{t - A:03d}.png')
    par = {int(r[0]): (int(r[1]), int(r[3])) for r in (l.split() for l in raw['02_GT/TRA/man_track.txt'].decode().splitlines())}
    rng = random.Random(3); tab = {}
    for t, tag, name in ((A, 'S', 'start_cells'), (B, 'E', 'end_cells')):
        g = tifffile.imread(io.BytesIO(raw[f'02_GT/TRA/man_track{t:04d}.tif'])).astype(int); ids = [int(i) for i in np.unique(g)[1:]]; rng.shuffle(ids); tab[tag] = {}
        with open(f'{out}/{name}.csv', 'w') as f:
            f.write('cell,x,y\n')
            for k, i in enumerate(ids, 1):   # the point deepest inside the cell
                tab[tag][i] = f'{tag}{k}'
                if tag == 'E' and f'E{k}' not in KEY: continue   # not agreed by the human tracks and the reference tracker
                d = nd.distance_transform_edt(np.pad(g == i, 1))[1:-1, 1:-1]; y, x = np.unravel_index(d.argmax(), d.shape); f.write(f'{tag}{k},{x},{y}\n')
    def root(c):
        while par[c][0] > A: c = par[c][1]
        return c
    json.dump({e: tab['S'][root(i)] for i, e in tab['E'].items()}, open(human, 'w'), indent=0)


if __name__ == '__main__': main(*sys.argv[1:3])
