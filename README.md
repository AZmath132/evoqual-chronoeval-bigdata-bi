# evoqual-chronoeval

Starter scaffold for multimodal data ingestion, temporal model evaluation, and a PostgreSQL star schema for BI.

## Project layout

```text
config/experiment_config.yaml       Experiment and quality-gate defaults
bi_solution/ddl_star_schema.sql     PostgreSQL BI schema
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

## Run tests

```bash
PYTHONPATH=src python -m pytest -q
```

## Set up the BI schema

Run `bi_solution/ddl_star_schema.sql` against a PostgreSQL database using your preferred client, for example:

```bash
psql "$DATABASE_URL" -f bi_solution/ddl_star_schema.sql
```

Keep database credentials in environment variables or a secrets manager; do not commit them to this repository.
