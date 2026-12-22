#!/usr/bin/env python3
"""build.py <out_dir>   Download four public datasets and write them as CSV. No value is changed: the only edits are the file
format, spelled-out column names and an added row number. Every download is checked against a SHA-256."""
import gzip, hashlib, io, os, sys, time, urllib.request, warnings
import numpy as np, pandas as pd, rdata

RAW = 'https://raw.githubusercontent.com'
SRC = {  # name: (url pinned to a commit, sha256)
    'bmt': (f'{RAW}/cran/KMsurv/4e408ea7960bf486bc9433b9ae8232063f351b7c/data/bmt.txt.gz', '6c562bbd4310c8f29abf5fa7fd5d852d802508bb2d371884f0d469b50d11b471'),
    'vpa': (f'{RAW}/cran/labstats/de6151f9bbf6a17e5d9a0ed65982c6c8eeae2901/data/VPA.rda', 'fa1d5804dd18ee30e636cdf2acccb6febd46aa7ca236b886e1ed08ff158e8688'),
    'hapmap': (f'{RAW}/genomicsclass/GSE5859/3d8cdd754c0b8cdd7053803803f30fc84d076e51/data/GSE5859.rda', 'a43fd2252a120cdee34f6b39d2747a0aae6258e7ffe8995e10b1d1109ddf64dd'),
    'whickham': (f'{RAW}/ProjectMOSAIC/mosaicData/5020909925e3daf6cb53073654d117be312e1a78/data/Whickham.rda', '22d745262f2f9a0ecfb2889b1c829e82ce7fce430f5bf693248e01d3b3501b05'),
}


def fetch(name):
    url, sha = SRC[name]
    for attempt in range(5):
        try:
            data = urllib.request.urlopen(url, timeout=120).read()
            assert hashlib.sha256(data).hexdigest() == sha, f'{name}: checksum differs'
            return data
        except Exception as e:  # noqa: BLE001  retry network errors
            if attempt == 4: raise
            print(f'{name}: {e!r}; retrying', file=sys.stderr); time.sleep(5 * (attempt + 1))


def rda(data, **classes):
    path = '/tmp/_x.rda'; open(path, 'wb').write(data)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        return rdata.conversion.convert(rdata.parser.parse_file(path), {**rdata.conversion.DEFAULT_CLASS_MAP, **classes})


def main(out):
    os.makedirs(out, exist_ok=True)
    for d in 'abcd': os.makedirs(f'{out}/study_{d}', exist_ok=True)
    # A: bone marrow transplants (Klein and Moeschberger, section 1.3; Copelan et al. 1991)
    b = pd.read_csv(io.BytesIO(gzip.decompress(fetch('bmt'))), sep=r'\s+')
    b.columns = ['disease_group', 'days_to_death_or_last_seen', 'days_to_relapse_death_or_last_seen', 'died', 'relapsed', 'relapsed_or_died',
                 'days_to_acute_gvhd', 'acute_gvhd', 'days_to_chronic_gvhd', 'chronic_gvhd', 'days_to_platelet_recovery', 'platelet_recovery',
                 'patient_age', 'donor_age', 'patient_male', 'donor_male', 'patient_cmv_positive', 'donor_cmv_positive', 'days_waited_for_transplant',
                 'fab_grade_4_or_5_aml', 'hospital', 'methotrexate']
    assert b.shape == (137, 22)
    b.insert(0, 'patient', range(1, 138)); b.to_csv(f'{out}/study_a/transplants.csv', index=False)
    # B: valproic acid litters (Mehta et al. 2011, the labstats subset)
    v = rda(fetch('vpa'))['VPA']; assert v.shape == (24, 5)
    v = v.rename(columns={'group': 'dam_injection', 'drug': 'pup_injection'}); v.insert(0, 'mouse', range(1, 25)); v['activity'] = v['activity'].astype(int)
    v.to_csv(f'{out}/study_b/activity.csv', index=False)
    # C: HapMap lymphoblastoid expression (GSE5859, as packaged by Love and Irizarry)
    keep = lambda obj, attrs: {'obj': obj, 'attrs': attrs}  # noqa: E731
    e = rda(fetch('hapmap'), **{k: keep for k in ['ExpressionSet', 'AnnotatedDataFrame', 'Versions', 'VersionedBiobase', 'MIAME', 'AssayData']})['e']['attrs']
    x = e['assayData']['exprs']; ph = e['phenoData']['attrs']['data']
    x = pd.DataFrame(np.asarray(x), index=list(x.coords[x.dims[0]].values), columns=list(x.coords[x.dims[1]].values)) if hasattr(x, 'dims') else x
    assert x.shape == (8793, 208) and list(x.columns) == list(ph['filename'])
    s = pd.DataFrame({'sample': [c.replace('.CEL.gz', '') for c in x.columns], 'population': list(ph['ethnicity']), 'array_processed': pd.to_datetime(np.asarray(ph['date'], dtype=float), unit='D').strftime('%Y-%m-%d')})
    x.columns = s['sample']; x.index.name = 'probe_set'
    s.to_csv(f'{out}/study_c/samples.csv', index=False); x.to_csv(f'{out}/study_c/expression.csv.gz')
    # D: Whickham thyroid and heart survey (Appleton, French and Vanderpump 1996)
    w = rda(fetch('whickham'))['Whickham']; assert w.shape == (1314, 3)
    w = pd.DataFrame({'woman': range(1, 1315), 'age_at_first_survey': w['age'].astype(int).values, 'smoker': w['smoker'].astype(str).values, 'status_20_years_later': w['outcome'].astype(str).values})
    w.to_csv(f'{out}/study_d/survey.csv', index=False)


if __name__ == '__main__':
    main(sys.argv[1])
