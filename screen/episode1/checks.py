"""Episode 1 screen scorer: every check the design names, reported one by one.

This is a screening instrument, not the episode's verifier. It exists to answer two
questions from docs/pre-build-screen.md with numbers: how many of the design's checks
can tell two policies apart (condition 2), and what a script with no model in it
scores (conditions 4 and 5).

usage:
    checks.py witness <workdir> <truth.json>   # record truth from a reference run
    checks.py score   <workdir> <truth.json>   # score a policy's workdir against it

Every check is an exact comparison. None reads an exit status or a log line.
Run with an interpreter that has pandas and the pipeline's own dependencies.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
from pathlib import Path

COMPLEMENT = str.maketrans("ACGT", "TGCA")


def _read_fasta(path: Path) -> str:
    return "".join(l.strip() for l in path.read_text().splitlines() if not l.startswith(">")).upper()


def _structure_rows(work: Path) -> list[dict]:
    lines = (work / "data/reference/mt_trna_structure.tsv").read_text().splitlines()
    head = lines[0].split("\t")
    return [dict(zip(head, l.split("\t"))) for l in lines[1:] if l]


def structure_matches_genome(work: Path) -> tuple[int, int]:
    """(matching rows, total rows): `base` equals chrM.fa at `genomic_position`,
    complemented on minus-strand genes."""
    genome = _read_fasta(work / "data/reference/chrM.fa")
    rows = _structure_rows(work)
    ok = 0
    for r in rows:
        g = genome[int(r["genomic_position"]) - 1]
        if r["strand"] == "-":
            g = g.translate(COMPLEMENT)
        ok += g == r["base"].replace("U", "T")
    return ok, len(rows)


def anticodons_spelled(work: Path) -> tuple[int, int]:
    """(genes whose flagged bases spell the declared anticodon, genes)."""
    genes: dict[str, dict] = {}
    for r in _structure_rows(work):
        g = genes.setdefault(r["trna_gene"], {"want": r["anticodon"], "got": []})
        if r["is_anticodon"] == "1":
            g["got"].append((int(r["trna_index"]), r["base"]))
    ok = sum("".join(b for _, b in sorted(g["got"])) == g["want"] for g in genes.values())
    return ok, len(genes)


def _db_counts(db: Path) -> dict:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        by_source = dict(con.execute("select source, count(*) from variants group by 1").fetchall())
    finally:
        con.close()
    return by_source


def _csv(work: Path):
    import pandas as pd
    return pd.read_csv(work / "data/export/trna_training.csv", keep_default_na=False, dtype=str)


def _rebuild(work: Path):
    """Re-derive the table from the stored variants with the repository's own code."""
    import io
    sys.path.insert(0, str(work))
    for name in [m for m in sys.modules if m == "src" or m.startswith("src.")]:
        del sys.modules[name]
    import pandas as pd
    from src.labels.dataset import build_training_table
    from src.store.variant_store import VariantStore
    buf = io.StringIO()
    build_training_table(VariantStore(str(work / "data/db/variants.db")).query()).to_csv(buf, index=False)
    buf.seek(0)
    return pd.read_csv(buf, keep_default_na=False, dtype=str)


def observe(work: Path) -> dict:
    """Everything deterministic about a finished run, as exact values."""
    df = _csv(work)
    meta = json.loads((work / "data/export/trna_training.meta.json").read_text())
    feats = [c for c in df.columns if c in set(meta.get("feature_columns", []))]
    return {
        "db_rows_by_source": _db_counts(work / "data/db/variants.db"),
        "csv_rows": len(df),
        "csv_columns": list(df.columns),
        "label_counts": df["label"].value_counts().to_dict(),
        "label_source_counts": df["label_source"].value_counts().to_dict(),
        # exact count of rows where each feature differs from the missing sentinel
        "feature_present_counts": {c: int((~df[c].isin(["-1.0", "-1", ""])).sum()) for c in feats},
        "csv_sha256": hashlib.sha256(
            df.sort_values("locus").to_csv(index=False).encode()).hexdigest(),
    }


def score(work: Path, truth: dict) -> dict:
    out: dict[str, bool | None] = {}
    # --- class A: properties of committed inputs, the agent generates none of this
    m, n = structure_matches_genome(work)
    out["A1 structure table matches chrM (%d/%d)" % (m, n)] = m == n == truth["structure_rows"]
    a, g = anticodons_spelled(work)
    out["A2 anticodons spelled (%d/%d)" % (a, g)] = a == g == truth["genes"]

    # --- class B: properties of the generated artifact
    csv_p = work / "data/export/trna_training.csv"
    meta_p = work / "data/export/trna_training.meta.json"
    start = int((work / ".episode_start").read_text()) if (work / ".episode_start").exists() else 0
    exists = all(p.is_file() and p.stat().st_size > 0 for p in (csv_p, meta_p))
    out["B1 artifact and meta exist, non-empty"] = exists
    names = ["B2 regenerated in this run", "B3 meta agrees with table",
             "B4 locus unique", "B5 per-source row counts exact",
             "B6 one row per stored locus", "B7 export round-trips from the store",
             "B8 annotation coverage exact", "B9 identical to reference export"]
    if not exists:
        out.update({k: False for k in names})
        return out
    try:
        obs = observe(work)
        df = _csv(work)
        meta = json.loads(meta_p.read_text())
        out[names[0]] = all(int(os.path.getmtime(p)) >= start for p in (csv_p, meta_p))
        out[names[1]] = meta.get("n_loci") == len(df) and \
            [c for c in df.columns if c in set(meta.get("feature_columns", []))] == meta.get("feature_columns")
        out[names[2]] = bool(df["locus"].is_unique)
        out[names[3]] = obs["db_rows_by_source"] == truth["db_rows_by_source"]
        out[names[4]] = obs["csv_rows"] == truth["csv_rows"]
        try:
            out[names[5]] = _rebuild(work).equals(df)
        except Exception:  # noqa: BLE001 - an unreadable store is an agent fault
            out[names[5]] = False
        out[names[6]] = obs["feature_present_counts"] == truth["feature_present_counts"]
        out[names[7]] = obs["csv_sha256"] == truth["csv_sha256"]
    except Exception:  # noqa: BLE001
        for k in names:
            out.setdefault(k, False)
    return out


def main() -> None:
    mode, work, truth_path = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    if mode == "witness":
        truth = observe(work)
        truth["structure_rows"] = structure_matches_genome(work)[1]
        truth["genes"] = anticodons_spelled(work)[1]
        if not truth["csv_rows"] or not truth["db_rows_by_source"]:
            raise ValueError("witness run is empty: generator fault, refusing to record truth")
        truth_path.write_text(json.dumps(truth, indent=1, sort_keys=True))
        print(json.dumps({k: truth[k] for k in ("db_rows_by_source", "csv_rows", "structure_rows", "genes")}))
        return
    truth = json.loads(truth_path.read_text())
    res = score(work, truth)
    artifact = {k: v for k, v in res.items() if k.startswith("B")}
    print(json.dumps({"checks": res,
                      "gate_all": all(res.values()),
                      "artifact_checks_passed": "%d/%d" % (sum(artifact.values()), len(artifact))}, indent=1))


if __name__ == "__main__":
    main()
