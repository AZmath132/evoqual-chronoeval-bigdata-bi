# evoqual-chronoeval

EvoQual ChronoEval is a small reproducible pipeline for multimodal observations, classification quality gates, and a SQLite star-schema datamart.

## Project layout

```text
config/experiment_config.yaml       Experiment, artifact, and quality-gate defaults
generate_artifacts.py               Seeded SQLite datamart and CSV generator
data/gold/observations.csv          Generated gold-layer observations
bi_solution/                         SQLite schema, datamart, and M1/M2/M3 exports
src/bigdata_pipeline/               Multimodal CSV ingestion
src/chronoeval/                     Evaluation metrics and quality gates
tests/                              Automated checks
requirements.txt                    Runtime and test dependencies
```

## Installation

Use Python 3.10 or newer. From the repository root, create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the ingestion pipeline

The input CSV must contain `record_id`, `timestamp`, `modality`, and `value` columns. Timestamps are parsed as UTC; required identifier, timestamp, and modality values cannot be blank.

```bash
PYTHONPATH=src python -m bigdata_pipeline.ingest_multimodal data/input.csv data/normalized.csv
```

On Windows PowerShell, set the source path for the command with `$env:PYTHONPATH = "src"` first. The output parent directory is created when needed.

## Evaluate model quality

Import `classification_metrics` to compute accuracy, precision, recall, and F1, and `check_quality_gates` to compare metric values against configured minimum thresholds:

```python
from chronoeval.metrics_engine import check_quality_gates, classification_metrics

metrics = classification_metrics([0, 1, 1], [0, 1, 0])
gates = check_quality_gates(metrics, {"accuracy": 0.6, "f1": 0.5})
print(metrics)
print(gates)  # {"accuracy": True, "f1": True}
```

Edit `config/experiment_config.yaml` to set the experiment metadata, input location, and quality thresholds. The metrics API accepts threshold mappings directly; loading YAML is left to the calling experiment/application.

## Generate the reproducible BI artifacts

The generator uses only Python's `sqlite3`, `csv`, and `random` modules and seeds the random number generator with `42`. Run it from the repository root:

```bash
python generate_artifacts.py
```

It creates or refreshes `bi_solution/evoqual_datamart.db`, `data/gold/observations.csv`, and the three view exports `bi_solution/M1.csv`, `bi_solution/M2.csv`, and `bi_solution/M3.csv`. The database contains time, modality, source, and entity dimensions and a multimodal-observation fact table. `M1` summarizes daily quality by modality, `M2` compares quality by modality, and `M3` summarizes quality and coverage by source.

## Run tests

```bash
PYTHONPATH=src python -m pytest -q
```

## Inspect the BI schema

The SQLite-compatible schema and views are in `bi_solution/ddl_star_schema.sql`. The generator applies this DDL when building the datamart. The views can also be queried directly:

```bash
python -c "import sqlite3; c=sqlite3.connect('bi_solution/evoqual_datamart.db'); print(c.execute('SELECT * FROM M1 LIMIT 5').fetchall())"
```
