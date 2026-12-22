import gzip, io
import pandas as pd

def load_manifest(path):
    with gzip.open(path, 'rt') as f:
        lines = f.read().split('\n')
    a = next(i for i, l in enumerate(lines) if l.startswith('IlmnID'))
    c = next(i for i, l in enumerate(lines) if l.startswith('[Controls]'))
    probes = pd.read_csv(io.StringIO('\n'.join(lines[a:c])), low_memory=False)
    ctrl = pd.read_csv(io.StringIO('\n'.join(lines[c + 1:])), header=None,
                       usecols=[0, 1, 2, 3], names=['addr', 'type', 'color', 'name'])
    return probes, ctrl.dropna(subset=['addr'])
