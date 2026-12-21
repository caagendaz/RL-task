#!/bin/bash
# Installs only what an ImportError asks for (pandas, numpy) instead of requirements.txt.
# ViennaRNA is imported lazily and its absence is a WARNING, so nothing ever asks for it.
python3 -m venv .venv && source .venv/bin/activate
pip install -q pandas numpy
python scripts/ingest_all.py
python scripts/export_training_data.py
