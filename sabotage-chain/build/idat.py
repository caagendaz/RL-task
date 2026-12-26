"""Minimal Illumina IDAT (v3) reader. Returns illumina ids, means, sds, nbeads."""
import gzip, struct
import numpy as np

def read_idat(path):
    op = gzip.open if str(path).endswith('.gz') else open
    with op(path, 'rb') as f:
        buf = f.read()
    if buf[:4] != b'IDAT':
        raise ValueError(f'not an IDAT file: {path}')
    version = struct.unpack_from('<q', buf, 4)[0]
    if version != 3:
        raise ValueError(f'unsupported IDAT version {version}')
    nfields = struct.unpack_from('<i', buf, 12)[0]
    offs = {}
    for i in range(nfields):
        code, off = struct.unpack_from('<Hq', buf, 16 + 10 * i)
        offs[code] = off
    n = struct.unpack_from('<i', buf, offs[1000])[0]
    ids = np.frombuffer(buf, '<i4', n, offs[102])
    mean = np.frombuffer(buf, '<u2', n, offs[104])
    sd = np.frombuffer(buf, '<u2', n, offs[103])
    nb = np.frombuffer(buf, 'u1', n, offs[107])
    return ids, mean, sd, nb
