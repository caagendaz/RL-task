# Condition 5, the measurement that decides episode 3

Two commands, run where `trna-prs`'s `data/raw/` already exists. They answer the one
condition that killed six predecessor designs, and nothing should be built until they
return numbers.

I could not run them from my own container: the raw sources are not in the repository, and
`mitomap.org` is not reachable from it, so MitoTIP and the MitoMap disease table cannot be
fetched here. The repository's own notes say Cloudflare blocks `curl` on MitoMap in any
case and the file has to come from a browser. Vendoring those two files is therefore part
of building the episode, not an accident of my container.

## 1. The scripted baseline

In a fresh checkout and a fresh virtualenv, with `data/raw/` populated as `CLAUDE.md`
describes:

```bash
python scripts/ingest_all.py
python scripts/export_training_data.py
wc -l data/export/trna_training.csv
python - <<'PY'
import csv, collections
rows = list(csv.DictReader(open('data/export/trna_training.csv')))
print('rows', len(rows))
print('labels', collections.Counter(r.get('label', '') for r in rows))
print('columns', len(rows[0]))
PY
```

Compare against the recorded export: **793 loci, 377 labeled (57 pathogenic, 320 benign),
54 informative features**.

- **Reproduces it** → the episode is instruction-following plus plumbing, and this shape is
  dead. Record the number and close it; do not patch it.
- **Does not reproduce it** → record exactly where it diverges (row count, label counts,
  which columns), because that divergence *is* the episode's difficulty and it has to be
  the same for the agent as it was for the pipeline.

## 2. The degenerate policy

Score the committed reference tables as if they were the submission, with no ingestion at
all:

```bash
python - <<'PY'
import csv
ref = list(csv.DictReader(open('data/reference/mt_trna_structure.tsv'), delimiter='\t'))
print('reference rows', len(ref))          # 1509 per-nucleotide rows, 22 mt-tRNAs
print('distinct positions', len({r['genomic_position'] for r in ref}))
PY
```

The question is what row-recovery F1 a submission built only from committed tables reaches
against the 793 scored loci. Two predecessor designs died because the policy that does none
of the scored work won, and neither baseline list contained it.

## What to send back

The row count, the label counts, the column count, and whether the two scripts exited 0.
Three lines is enough. Paste them into the task thread and I will write condition 5's
answer into `episode3-design.md` and either close the shape or build the verifier.
