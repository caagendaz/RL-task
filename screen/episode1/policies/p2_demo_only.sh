#!/bin/bash
# Runs the synthetic demo the README lists before the real ingest, and stops.
python3 -m venv .venv && source .venv/bin/activate
pip install -q -r requirements.txt
python -m src.pipeline
