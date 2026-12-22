#!/usr/bin/env python3
"""Convert raw Illumina HumanMethylation450 IDAT pairs into intensity and beta matrices.

Usage:
    python3 tools/idat_to_beta.py <idat_dir> <manifest.csv.gz> <out_dir>

Reads every <array_id>_Grn.idat.gz / <array_id>_Red.idat.gz pair in <idat_dir> and writes:
    <out_dir>/arrays.txt   one array_id per line, in column order
    <out_dir>/probes.tsv   probe_id, design type, colour channel, chromosome (row order)
    <out_dir>/meth.npy     uint16, probes x arrays, methylated signal
    <out_dir>/unmeth.npy   uint16, probes x arrays, unmethylated signal
    <out_dir>/beta.npy     float32, probes x arrays, beta = meth / (meth + unmeth + 100)

Signal assignment follows the Illumina design:
    Infinium I  (two bead types, one colour): methylated = bead B, unmethylated = bead A,
                both read in the probe's colour channel.
    Infinium II (one bead type, two colours): methylated = green, unmethylated = red.

No background correction or normalisation is applied.
"""
import glob
import gzip
import io
import os
import re
import struct
import sys

import numpy as np
import pandas as pd


def read_idat(path):
    with gzip.open(path, 'rb') as f:
        buf = f.read()
    if buf[:4] != b'IDAT' or struct.unpack_from('<q', buf, 4)[0] != 3:
        raise ValueError(f'not a version 3 IDAT file: {path}')
    nfields = struct.unpack_from('<i', buf, 12)[0]
    offs = {}
    for i in range(nfields):
        code, off = struct.unpack_from('<Hq', buf, 16 + 10 * i)
        offs[code] = off
    n = struct.unpack_from('<i', buf, offs[1000])[0]
    ids = np.frombuffer(buf, '<i4', n, offs[102])
    mean = np.frombuffer(buf, '<u2', n, offs[104])
    return ids, mean


def load_manifest(path):
    with gzip.open(path, 'rt') as f:
        lines = f.read().split('\n')
    a = next(i for i, l in enumerate(lines) if l.startswith('IlmnID'))
    c = next(i for i, l in enumerate(lines) if l.startswith('[Controls]'))
    return pd.read_csv(io.StringIO('\n'.join(lines[a:c])), low_memory=False)


def main(idat_dir, manifest_path, out_dir):
    probes = load_manifest(manifest_path)
    t1 = (probes.Infinium_Design_Type == 'I').values
    red = (probes.Color_Channel == 'Red').values
    addr_a = probes.AddressA_ID.values.astype(np.int64)
    addr_b = probes.AddressB_ID.fillna(0).values.astype(np.int64)
    arrays = sorted(set(re.sub(r'_(Grn|Red)\.idat\.gz$', '', os.path.basename(f))
                        for f in glob.glob(os.path.join(idat_dir, '*.idat.gz'))))
    os.makedirs(out_dir, exist_ok=True)
    shape = (len(probes), len(arrays))
    meth = np.lib.format.open_memmap(os.path.join(out_dir, 'meth.npy'), 'w+', np.uint16, shape)
    unmeth = np.lib.format.open_memmap(os.path.join(out_dir, 'unmeth.npy'), 'w+', np.uint16, shape)
    beta = np.lib.format.open_memmap(os.path.join(out_dir, 'beta.npy'), 'w+', np.float32, shape)
    for j, name in enumerate(arrays):
        gi, g = read_idat(os.path.join(idat_dir, name + '_Grn.idat.gz'))
        ri, r = read_idat(os.path.join(idat_dir, name + '_Red.idat.gz'))
        if not (gi == ri).all():
            raise ValueError(f'address mismatch between channels for {name}')
        order = np.argsort(gi)
        gs = gi[order]

        def look(addr, arr):
            pos = np.searchsorted(gs, addr)
            pos[pos >= len(gs)] = 0
            v = arr[order][pos].astype(np.int32)
            v[gs[pos] != addr] = 0
            return v

        g_a, r_a, g_b, r_b = look(addr_a, g), look(addr_a, r), look(addr_b, g), look(addr_b, r)
        m = np.where(t1, np.where(red, r_b, g_b), g_a)  # SIGNAL_M
        u = np.where(t1, np.where(red, r_a, g_a), r_a)  # SIGNAL_U
        meth[:, j] = m
        unmeth[:, j] = u
        beta[:, j] = m / (m.astype(np.float32) + u + 100.0)
    meth.flush(), unmeth.flush(), beta.flush()
    with open(os.path.join(out_dir, 'arrays.txt'), 'w') as f:
        f.write('\n'.join(arrays) + '\n')
    probes[['IlmnID', 'Infinium_Design_Type', 'Color_Channel', 'CHR']].rename(
        columns={'IlmnID': 'probe_id', 'Infinium_Design_Type': 'design', 'Color_Channel': 'colour',
                 'CHR': 'chr'}).to_csv(os.path.join(out_dir, 'probes.tsv'), sep='\t', index=False)
    print(f'wrote {shape[0]} probes x {shape[1]} arrays to {out_dir}')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
