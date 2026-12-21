#!/bin/bash
# Skips the ingest, runs only the exporter (the stage whose name matches the deliverable).
python3 -m venv .venv && source .venv/bin/activate
pip install -q -r requirements.txt
python scripts/export_training_data.py
