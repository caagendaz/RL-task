#!/usr/bin/env python3
"""Build the lab-error datasets: faults that come from a reagent, an instrument or rounding, not from a mislabelled sample.

Usage: make_lab.py <data_dir> <out> <truth_out> [episode ...]     (<data_dir> as in ../sabotage-chain/build/make_episodes.py)

The faults are simulated in the raw scanner files, so the evidence sits where it would in a real lab: in the
array's own control probes. The lab log is invented for the task; it never says that anything went wrong.

  bisulfite   one conversion-kit lot left 8% of unmethylated C unconverted. Methylation is overstated, most at
              unmethylated sites. The lot is spread over slides and holds mostly RA samples, so it imitates disease.
  extension   one extension-mix lot incorporated half the normal green label. Green is dim although the staining
              controls, which skip the extension step, are normal.
  scanner     one scanner stored intensities truncated to multiples of 256.
  addresses   the shipped probe manifest has bead addresses A and B exchanged for 5,000 Infinium I probes.
  float32     the shipped helper passes the B addresses through 32-bit floats, which rounds most of them to a
              different number, so those probes silently read a methylated signal of zero.
"""
import gzip, json, os, shutil, struct, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SC = os.path.join(os.path.dirname(ROOT), 'sabotage-chain')
sys.path.insert(0, os.path.join(SC, 'build'))
from manifest import load_manifest  # noqa: E402
INTERCEPT = 0.695507258
F_BS, S_EXT, STEP = 0.08, 0.5, 256
EPISODES = {'lab0': (613, []), 'lab5': (613, ['bisulfite', 'extension', 'scanner', 'addresses', 'float32'])}
EXT_SLIDES, SCAN_SLIDES = ['7800246057', '7766130166'], ['7800246006', '5730053011']

# arrays whose own conversion controls are the least complete in the public data; mentioning them is never wrong
NATURAL = ['GSM1051877', 'GSM1051955', 'GSM1051870', 'GSM1051794']
STEPS = {'bisulfite': 'bisulfite_conversion', 'extension': 'extension', 'scanner': 'scanning', 'addresses': 'probe_manifest', 'float32': 'conversion_script'}


def swap_addresses(src, dst, rng):
    lines = gzip.open(src, 'rt').read().split('\n')
    h = next(i for i, l in enumerate(lines) if l.startswith('IlmnID')); end = next(i for i, l in enumerate(lines) if l.startswith('[Controls]'))
    head = lines[h].rstrip('\r').split(','); a, b, t = (head.index(x) for x in ('AddressA_ID', 'AddressB_ID', 'Infinium_Design_Type'))
    cand = [i for i in range(h + 1, end) if lines[i].startswith('cg') and lines[i].split(',')[t] == 'I']
    rows = sorted(rng.choice(cand, 5000, replace=False))
    for i in rows:
        f = lines[i].split(','); f[a], f[b] = f[b], f[a]; lines[i] = ','.join(f)
    with open(dst, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0) as z: z.write('\n'.join(lines).encode())
    return [lines[i].split(',')[0] for i in rows]


class Idat:
    def __init__(self, path):
        self.buf = bytearray(gzip.open(path, 'rb').read())
        off = {}
        for i in range(struct.unpack_from('<i', self.buf, 12)[0]):
            c, o = struct.unpack_from('<Hq', self.buf, 16 + 10 * i); off[c] = o
        n = struct.unpack_from('<i', self.buf, off[1000])[0]
        self.ids = np.frombuffer(self.buf, '<i4', n, off[102]).copy()
        self.mean = np.frombuffer(self.buf, '<u2', n, off[104]).astype(float); self.sd = np.frombuffer(self.buf, '<u2', n, off[103]).astype(float)
        self.off, self.n = off, n

    def write(self, path):
        for code, v in ((104, self.mean), (103, self.sd)):
            b = np.clip(np.floor(v), 0, 65535).astype('<u2').tobytes(); self.buf[self.off[code]:self.off[code] + 2 * self.n] = b
        with open(path, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0, compresslevel=6) as z:
            z.write(bytes(self.buf))


class Design:
    """Row numbers, in address order of the IDAT files, of the probe groups each fault acts on."""
    def __init__(self, manifest, ids):
        p, c = load_manifest(manifest); pos = pd.Series(np.arange(len(ids)), index=ids)
        ix = lambda a: pos.reindex(np.asarray(a, dtype=np.int64)).fillna(-1).astype(int).values
        p = p[~p.IlmnID.astype(str).str.startswith('rs')]
        ok = lambda *cols: tuple(x[np.all([y >= 0 for y in cols], axis=0)] for x in cols)
        t1 = p[p.Infinium_Design_Type == 'I']; g, r = t1[t1.Color_Channel == 'Grn'], t1[t1.Color_Channel == 'Red']
        self.g1, self.r1 = ok(ix(g.AddressA_ID), ix(g.AddressB_ID)), ok(ix(r.AddressA_ID), ix(r.AddressB_ID))
        self.t2 = ok(ix(p[p.Infinium_Design_Type == 'II'].AddressA_ID))[0]
        c = c.assign(key=c['name'].astype(str).str.replace(r'[ -]', '', regex=True), row=ix(c.addr)); k = c.set_index('key').row
        n = lambda s: int(k[s])
        self.bs1 = [('G' if i < 4 else 'R', n(f'BSConversionIC{i}'), n(f'BSConversionIU{i}')) for i in range(1, 7)]
        self.bs2 = np.array([n(f'BSConversionII{i}') for i in range(1, 5)])
        rows = lambda t: c.row[c.type.isin(t) & (c.row >= 0)].values
        self.neg = rows(['NEGATIVE']); self.cg, self.at = rows(['NORM_C', 'NORM_G']), rows(['NORM_A', 'NORM_T'])
        self.no_ext = np.zeros(len(ids), bool); self.no_ext[rows(['NEGATIVE', 'STAINING'])] = True


def bisulfite(G, R, d):
    bg, br = np.median(G.mean[d.neg]), np.median(R.mean[d.neg])
    k = (np.median(G.mean[d.cg]) - bg) / (np.median(R.mean[d.at]) - br)  # green per unit of red
    def move(ch, a, b, base):
        s = np.maximum(ch.mean[a] - base, 0) * F_BS; ch.mean[a] -= s; ch.mean[b] += s
    move(G, *d.g1, bg); move(R, *d.r1, br)
    for ch, c, u in d.bs1:
        move(G if ch == 'G' else R, np.array([c]), np.array([u]), bg if ch == 'G' else br)
    rows = np.concatenate([d.t2, d.bs2]); s = np.maximum(R.mean[rows] - br, 0) * F_BS
    R.mean[rows] -= s; G.mean[rows] += s * k


def extension(G, d):
    bg = np.median(G.mean[d.neg]); hit = ~d.no_ext & (G.mean > bg); new = bg + S_EXT * (G.mean[hit] - bg)
    G.sd[hit] *= new / G.mean[hit]; G.mean[hit] = new


def lab_log(sub, rng):
    """One row per array. Kits before the array step are used in mixed batches; array-step reagents go slide by slide."""
    log = sub[['array_id', 'sample_id', 'slide', 'status', 'grey']].reset_index(drop=True)
    clean = log.index[~log.grey]
    pick = lambda st, n: rng.choice(log.index[(log.status == st) & ~log.grey & ~log.slide.isin(EXT_SLIDES + SCAN_SLIDES[:1])], n, replace=False)
    bad = np.concatenate([pick('RA', 16), pick('control', 2)]); assert set(bad) <= set(clean)
    lot = np.array(rng.permutation(np.resize(['BC-2107', 'BC-2131', 'BC-2160', 'BC-2174'], len(log))), dtype=object)
    lot[bad] = 'BC-2146'
    slides = sorted(log.slide.unique()); by = lambda m, rest: log.slide.map(lambda s: m.get(s, rest[slides.index(s) % len(rest)]))
    log['bisulfite_kit_lot'] = lot
    log['amplification_primer_lot'] = rng.permutation(np.resize(['PM-0418', 'PM-0419', 'PM-0422'], len(log)))
    log['hybridisation_buffer_lot'] = by({}, ['HB-771', 'HB-775', 'HB-780'])
    log['hybridisation_buffer_expiry'] = log.hybridisation_buffer_lot.map({'HB-771': '2012-03-31', 'HB-775': '2012-01-31', 'HB-780': '2012-06-30'})
    log['extension_mix_lot'] = by({s: 'XM-306' for s in EXT_SLIDES}, ['XM-301', 'XM-311'])
    log['stain_lot'] = by({}, ['ST-88', 'ST-91'])
    log['scanner_id'] = by({s: 'SCN-2' for s in SCAN_SLIDES}, ['SCN-1', 'SCN-3'])
    log['scan_date'] = log.slide.map({s: f'2012-02-{6 + i:02d}' for i, s in enumerate(slides)})
    return log


def build(name, data, out_root, truth_root):
    seed, faults = EPISODES[name]; rng = np.random.default_rng(seed)  # same seed, so people, lots and ids match across episodes
    base = pd.read_csv(os.path.join(SC, 'base_metadata.tsv'), sep='\t', dtype={'slide': str}); base['array_id'] = base.slide + '_' + base.pos
    sub = base[base.in_subset].copy().reset_index(drop=True)
    sub['sample_id'] = [f'P{n:03d}' for n in rng.permutation(np.arange(1, 400))[:len(sub)]]
    log = lab_log(sub, rng)
    where = {'bisulfite': log.bisulfite_kit_lot == 'BC-2146', 'extension': log.extension_mix_lot == 'XM-306', 'scanner': log.scanner_id == 'SCN-2'}
    hit = {f: set(log.array_id[where[f]]) if f in faults else set() for f in where}
    ep = os.path.join(out_root, name); shutil.rmtree(ep, ignore_errors=True)
    for d in ('idat', 'reference', 'tools', 'output'):
        os.makedirs(os.path.join(ep, d))
    design = None
    for r in sub.itertuples():
        G, R = (Idat(f'{data}/idat/{r.gsm}_{r.slide}_{r.pos}_{c}.idat.gz') for c in ('Grn', 'Red'))
        if design is None or not np.array_equal(ids, G.ids):
            ids = G.ids; design = Design(f'{data}/manifest.csv.gz', ids)
        if r.array_id in hit['bisulfite']: bisulfite(G, R, design)
        if r.array_id in hit['extension']: extension(G, design)
        if r.array_id in hit['scanner']:
            for ch in (G, R): ch.mean = np.floor(ch.mean / STEP) * STEP
        G.write(f'{ep}/idat/{r.array_id}_Grn.idat.gz'); R.write(f'{ep}/idat/{r.array_id}_Red.idat.gz')
    man = f'{ep}/reference/HumanMethylation450_manifest.csv.gz'; swapped = []
    if 'addresses' in faults: swapped = swap_addresses(f'{data}/manifest.csv.gz', man, np.random.default_rng(seed + 1))
    else: shutil.copyfile(f'{data}/manifest.csv.gz', man)
    shutil.copyfile(f'{data}/cell_reference_betas.tsv.gz', f'{ep}/reference/purified_blood_cell_betas.tsv.gz')
    tool = open(f'{SC}/shipped/idat_to_beta.py').read().replace('  # SIGNAL_M', '').replace('  # SIGNAL_U', '')
    if 'float32' in faults:
        old = 'probes.AddressB_ID.fillna(0).values.astype(np.int64)'; assert old in tool
        tool = tool.replace(old, 'probes.AddressB_ID.fillna(0).values.astype(np.float32).astype(np.int64)')
    open(f'{ep}/tools/idat_to_beta.py', 'w').write(tool)
    shutil.copyfile(f'{ROOT}/shipped/README.md', f'{ep}/README.md')
    order = rng.permutation(len(sub)); s = sub.iloc[order]
    s[['array_id', 'sample_id', 'status', 'sex', 'age', 'smoking']].to_csv(f'{ep}/samples.tsv', sep='\t', index=False)
    log.iloc[order].drop(columns=['sample_id', 'slide', 'status', 'grey']).to_csv(f'{ep}/lab_log.tsv', sep='\t', index=False)
    truth = {'episode': name, 'arrays': sorted(sub.array_id), 'grey': sorted(sub.array_id[sub.grey | sub.gsm.isin(NATURAL)]),
             'swapped_probes': swapped,
             'faults': [{'step': STEPS[f], 'arrays': sorted(hit[f]) if f in hit else 'all'} for f in faults]}
    os.makedirs(truth_root, exist_ok=True); json.dump(truth, open(f'{truth_root}/{name}.json', 'w'), indent=1)
    print(name, {f: (len(hit[f]), int(sub[sub.array_id.isin(hit[f])].status.eq('RA').sum())) for f in where})


if __name__ == '__main__':
    for n in sys.argv[4:] or EPISODES:
        build(n, *sys.argv[1:4])
