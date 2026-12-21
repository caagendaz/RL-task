#!/usr/bin/env python3
"""Build task/questions.json, key.json and spec.json.
Usage: build_key.py <answers_from_authors_counts.json> <hours>
Key values come from two sources:
  paper   numbers printed in the paper's results text
  deposit numbers computed from the authors' own deposited gene-count table (GEO GSE312907) with
          ref/answers.R; used for the per-gene fold changes that the paper shows only in a figure
Tolerances are set from the gap between the published values and an independent reproduction
from the raw reads with current tool versions (see README)."""
import json, sys, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
dep = json.load(open(sys.argv[1])); hours = sys.argv[2]
REL, LFC = 0.10, 0.15
A, N, S = "ATP effect in wild type (WT with ATP against WT without ATP)", "ATP effect in the NTT1 strain (NTT1 with ATP against NTT1 without ATP)", "strain effect (NTT1 without ATP against WT without ATP)"
paper = [
 ("wt_atp_deg", 500, f"Number of differentially expressed genes (adjusted p <= 0.05) for the {A}."),
 ("wt_atp_up", 198, f"Number of those genes that are upregulated, for the {A}."),
 ("wt_atp_down", 302, f"Number of those genes that are downregulated, for the {A}."),
 ("ntt_atp_deg", 1034, f"Number of differentially expressed genes (adjusted p <= 0.05) for the {N}."),
 ("ntt_atp_up", 586, f"Number of those genes that are upregulated, for the {N}."),
 ("ntt_atp_down", 448, f"Number of those genes that are downregulated, for the {N}."),
 ("shared_up", 146, "Number of genes that are differentially expressed and upregulated in both ATP comparisons."),
 ("shared_down", 188, "Number of genes that are differentially expressed and downregulated in both ATP comparisons."),
 ("strain_nominal", 360, f"Number of genes with unadjusted p < 0.05 for the {S}."),
 ("strain_nominal_up", 92, f"Number of those genes (unadjusted p < 0.05) that are upregulated, for the {S}."),
 ("strain_nominal_down", 268, f"Number of those genes (unadjusted p < 0.05) that are downregulated, for the {S}."),
]
genes = [("RGS2", "YOR107W"), ("GPA2", "YER020W"), ("TPK1", "YJL164C"), ("YAK1", "YJL141C"), ("MSN4", "YKL062W")]
paper_lfc = {"lfc_wt_RGS2": 1.74, "lfc_ntt_RGS2": 1.88}
qs, key, spec, src = [], {}, {}, {}
for i, v, q in paper:
    qs.append(dict(id=i, question=q, unit="genes", tolerance=f"within {int(REL*100)}% of the published value"))
    key[i] = v; spec[i] = dict(type="rel", tol=REL); src[i] = "paper"
for comp, lab, txt in (("wt_atp", "wt", A), ("ntt_atp", "ntt", N)):
    for name, gid in genes:
        i = f"lfc_{lab}_{name}"
        qs.append(dict(id=i, question=f"DESeq2 log2 fold change of {name} ({gid}) for the {txt}.", unit="log2 fold change",
                       tolerance=f"within {LFC} of the published value", gene_id=gid, comparison=comp))
        d = dep[i]
        if i in paper_lfc:
            assert abs(d - paper_lfc[i]) < 0.005, (i, d)
            key[i] = paper_lfc[i]; src[i] = "paper"
        else:
            key[i] = round(d, 3); src[i] = "deposit"
        spec[i] = dict(type="abs", tol=LFC)
for i, v, q in paper:  # the deposited counts must reproduce the paper's counts closely, or the key is suspect
    assert abs(dep[i] - v) <= 0.01 * v + 1, (i, dep[i], v)
json.dump(qs, open(f"{root}/task/questions.json", "w"), indent=1)
json.dump(key, open(f"{root}/key.json", "w"), indent=1); json.dump(spec, open(f"{root}/spec.json", "w"), indent=1)
json.dump(src, open(f"{root}/key_sources.json", "w"), indent=1)
t = open(f"{root}/task/TASK.md").read()
open(f"{root}/task/TASK.md", "w").write(t.replace("__HOURS__", hours))
print(len(qs), "questions;", sum(v == "paper" for v in src.values()), "from the paper text,", sum(v == "deposit" for v in src.values()), "from the authors' deposited counts")
