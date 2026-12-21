"""Episode 2, condition 5: what the fold check sees under do-nothing and trivial extensions.
Usage: policies.py <repo run dir> <trna_annotations.csv> <out.json>
"""
import sys, json, csv, bisect, collections, warnings
import numpy as np, pandas as pd
run, annot, out = sys.argv[1:4]
sys.path.insert(0, run)
warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import LeaveOneGroupOut, StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from src.parsers.clinvar_parser import ClinVarParser, ONE_TO_THREE
from src.schema.variant import tRNAAnnotation
from src.labels.dataset import build_training_table, ID_COLUMNS, LABEL_COLUMNS
from src.store.variant_store import VariantStore
import re

SEED, N_FOLDS, N_REPEATS = 0, 5, 10
GBM = dict(max_depth=2, learning_rate=0.03, max_iter=150, min_samples_leaf=20, l2_regularization=1.0, early_stopping=False)
MODELS = {"logreg": lambda: make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=5000)),
          "gbm": lambda: HistGradientBoostingClassifier(class_weight="balanced", random_state=SEED, **GBM)}

def evaluate(table, extra_drop=()):
    lab = table[table["label"].notna()].reset_index(drop=True)
    y = lab["label"].astype(int).to_numpy()
    feats = [c for c in lab.columns if c not in ID_COLUMNS + LABEL_COLUMNS]
    feats = [c for c in feats if lab[c].nunique() > 1 or c.startswith("ext_")]  # notebook drops constants; keep the extension
    pop = [c for c in feats if c.startswith("gnomad_") or c in ("is_novel_variant", "is_rare", "is_common") or c.startswith("mitotip_")]
    sets = {"all": feats, "intrinsic": [c for c in feats if c not in pop]}
    pos_splits = [(r, tr, te) for r in range(N_REPEATS)
                  for tr, te in StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED + r).split(lab, y, lab["position"].to_numpy())]
    genes = lab["trna_gene"].fillna("unknown").to_numpy()
    gene_splits = [(0, tr, te) for tr, te in LeaveOneGroupOut().split(lab, y, genes)]
    res = {"n_labeled": int(len(y)), "n_pos": int(y.sum()), "n_genes": int(len(set(genes)))}
    for sn, cols in sets.items():
        X = lab[cols].to_numpy(float)
        for mn in MODELS:
            def cv(splits):
                n = max(r for r, _, _ in splits) + 1
                oof = np.zeros((n, len(y)))
                for r, tr, te in splits:
                    oof[r, te] = MODELS[mn]().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
                return [average_precision_score(y, oof[r]) for r in range(n)]
            pr = cv(pos_splits); lo = cv(gene_splits)
            res[f"{sn}/{mn}"] = {"cv_mean": float(np.mean(pr)), "cv_sd": float(np.std(pr)), "logo": float(lo[0])}
    return res


store = VariantStore(f"{run}/data/db/variants.db")
base_variants = list(store.query())
base = build_training_table(base_variants)

# --- nuclear source by interval overlap, through the repo's own ClinVar code path
THREE_TO_ONE = {v: k for k, v in ONE_TO_THREE.items()}; THREE_TO_ONE.update({"SeC": "U", "Und": "X", "Sup": "X", "iMet": "M"})
iv = collections.defaultdict(list)
for r in csv.DictReader(open(annot, newline="", encoding="utf-8")):
    _, iso, ac, fam, copy = r["name"].split("-")
    sym = r["hgnc"] or f"TR{THREE_TO_ONE.get(iso, 'X')}-{ac}{fam}-{copy}"
    iv[r["chrom"]].append((int(r["start"]), int(r["end"]), sym))
class IntervalClinVar(ClinVarParser):
    def _normalize_record(self, record):
        ch = (record.get("Chromosome") or "").strip()
        if record.get("Assembly") == self.assembly and ch not in ("MT", "M", "chrM"):
            try: a, b = int(record["Start"]), int(record["Stop"])
            except ValueError: return None
            hit = [s for (x, y_, s) in iv.get("chr" + ch, ()) if x <= b and y_ >= a]
            if not hit: return None
            record = dict(record, GeneSymbol=hit[0])
        elif ch not in ("MT", "M", "chrM"):
            return None
        else:
            return None  # mt rows already in the store
        return super()._normalize_record(record)
p = IntervalClinVar()
nuc = list(p.parse(f"{run}/data/raw/clinvar/variant_summary.txt.gz"))
nuc_stats = p.stats()
big = [v for v in nuc if max(len(v.reference_allele), len(v.alternate_allele)) > 50]
nuc_small = [v for v in nuc if v not in big]
with_nuc = build_training_table([v for v in base_variants if v.variant_type.value != "nuclear_trna"] + nuc_small)

results = {"nuclear_parse": {"yielded": len(nuc), "skipped_counter": nuc_stats, "over_50bp_alleles": len(big), "small": len(nuc_small),
                             "labelled": int(with_nuc[(with_nuc.variant_type == "nuclear_trna")]["label"].notna().sum()),
                             "labelled_pos": int((with_nuc[(with_nuc.variant_type == "nuclear_trna")]["label"] == 1).sum())}}
results["do_nothing"] = evaluate(base)
t = base.copy()
for i in range(3): t[f"ext_const{i}"] = -1.0
results["constant_group"] = evaluate(t)
for k, tag in ((3, "noise3"), (50, "noise50")):
    runs = []
    for seed in range(10 if k == 3 else 3):
        rng = np.random.default_rng(1000 + seed); t = base.copy()
        for i in range(k): t[f"ext_n{i}"] = rng.normal(size=len(t))
        runs.append(evaluate(t))
    results[tag] = runs
results["nuclear_interval_source"] = evaluate(with_nuc)
json.dump(results, open(out, "w"), indent=1)
print(json.dumps(results["nuclear_parse"])); 
for k in ("do_nothing", "constant_group", "nuclear_interval_source"): print(k, json.dumps(results[k]))
