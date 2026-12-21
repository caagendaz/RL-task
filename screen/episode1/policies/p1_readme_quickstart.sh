#!/bin/bash
# The repository README's own "Quick start", verbatim, minus the test and demo lines.
# No model, no validation, no reading of any output.
python3 -m venv .venv && source .venv/bin/activate
pip install -q -r requirements.txt
python scripts/ingest_all.py
python scripts/export_training_data.py
