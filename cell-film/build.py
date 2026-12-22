#!/usr/bin/env python3
"""build.py <DIC-C2DH-HeLa.zip> <data_dir> <key.json>   two films as PNG frames, the cells to trace, and the key from the human tracks."""
import io, json, os, random, sys, zipfile
import numpy as np
from PIL import Image
# last-frame cells by annotation number -> (first-frame cell, first frame in which the cell is separate from its sister)
KEY = {'01': {3: (1, 30), 4: (1, 30), 8: (7, 36), 10: (7, 36), 12: (11, 62), 14: (11, 62), 16: (15, 22), 18: (15, 22), 21: (19, 11),
              24: (23, 66), 26: (23, 66), 28: (27, 60), 30: (27, 60), 36: (32, 64)},
       '02': {2: (1, 49), 4: (1, 49), 6: (5, 54), 8: (5, 54), 11: (9, 78), 12: (9, 78), 16: (13, 46), 17: (13, 46), 19: (18, 60),
              24: (23, 69), 25: (23, 69), 44: (28, 26), 45: (28, 26), 22: (22, None)}}
# links that the annotation leaves open because of a gap; each was confirmed by eye in the frames around the division
BY_EYE = {('02', 19): 18, ('02', 24): 23, ('02', 25): 23, ('02', 45): 28}


def main(src, out, key):
    z = zipfile.ZipFile(src); R = 'DIC-C2DH-HeLa/'; img = lambda p: np.array(Image.open(io.BytesIO(z.read(R + p)))); rng = random.Random(5); ans = {}
    for film, (seq, cells) in zip(('film_1', 'film_2'), KEY.items()):
        os.makedirs(f'{out}/{film}', exist_ok=True); par = {int(a): (int(b), int(p)) for a, b, _, p in (l.split() for l in z.read(f'{R}{seq}_GT/TRA/man_track.txt').decode().splitlines())}
        for c, (f, t) in cells.items():   # the table above must agree with the annotation
            if t is None: assert c == f and par[c][0] == 0; continue
            assert par[c][1] == f or BY_EYE[seq, c] == f, (seq, c)
            assert par[c][0] == t or (seq, c) == ('02', 45), (seq, c)
        for t in range(84): Image.fromarray(img(f'{seq}/t{t:03d}.tif')).save(f'{out}/{film}/frame_{t:03d}.png')
        def table(t, ids, tag):
            g = img(f'{seq}_GT/TRA/man_track{t:03d}.tif'); ids = sorted(ids); rng.shuffle(ids); rows = {}
            for i, c in enumerate(ids, 1):
                y, x = np.nonzero(g == c); assert len(y); rows[c] = f'{tag}{i}', int(round(x.mean())), int(round(y.mean()))
            return rows
        first = [c for c, (b, _) in par.items() if b == 0 and (img(f'{seq}_GT/TRA/man_track000.tif') == c).any()]
        A, B = table(0, first, 'S'), table(83, cells, 'E')
        for name, T in (('start_cells', A), ('end_cells', B)):
            with open(f'{out}/{film}/{name}.csv', 'w') as f: f.write('cell,x,y\n' + ''.join('%s,%d,%d\n' % r for r in T.values()))
        ans[film] = {B[c][0]: {'ancestor': A[f][0], 'born_frame': t} for c, (f, t) in cells.items()}
        pos = {c: min(A, key=lambda a: (A[a][1] - B[c][1]) ** 2 + (A[a][2] - B[c][2]) ** 2) for c in cells}
        print(film, len(A), 'start cells;', sum(pos[c] == cells[c][0] for c in cells), 'of', len(cells), 'end cells lie nearest their own ancestor')
    json.dump(ans, open(key, 'w'), indent=1)


if __name__ == '__main__': main(*sys.argv[1:4])
