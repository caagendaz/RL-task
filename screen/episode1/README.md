# Episode 1 screen scripts

Supports `docs/episode1-screen.md`. No model calls.

```bash
# <pipeline_repo> is a checkout of caagendaz/trna-prs; <raw> holds clinvar/, gnomad/, ...
./run_policy.sh <pipeline_repo> <raw> policies/p1_readme_quickstart.sh work/witness
./run_policy.sh <pipeline_repo> <raw> policies/p1_readme_quickstart.sh work/p1
python checks.py witness work/witness work/truth.json   # records truth; keep it private
python checks.py score   work/p1      work/truth.json
```

`run_policy.sh` takes an optional fifth argument naming a folder under `data/raw/` to
remove before the policy runs. `checks.py` needs pandas and the pipeline's dependencies.
