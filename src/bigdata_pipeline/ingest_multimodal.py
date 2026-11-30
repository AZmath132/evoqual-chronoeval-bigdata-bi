"""Validate and normalize multimodal observations stored in CSV files."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ("record_id", "timestamp", "modality", "value")


def normalize_observations(input_path: str | Path) -> pd.DataFrame:
    """Load a CSV and validate its required identifiers and UTC timestamps."""
    frame = pd.read_csv(input_path)
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing_columns:
        raise ValueError(f"Input is missing required columns: {', '.join(missing_columns)}")

    for column in ("record_id", "modality"):
        frame[column] = frame[column].astype("string").str.strip()
        if frame[column].isna().any() or frame[column].eq("").any():
            raise ValueError(f"Column '{column}' must not contain blank values")

    if frame["timestamp"].isna().any():
        raise ValueError("Column 'timestamp' must not contain blank values")
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, errors="raise")
    return frame


def ingest_csv(input_path: str | Path, output_path: str | Path) -> int:
    """Normalize observations and write them to a CSV; return rows written."""
    frame = normalize_observations(input_path)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination, index=False)
    return len(frame)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Path to the source observations CSV")
    parser.add_argument("output", help="Path for the normalized CSV")
    args = parser.parse_args()
    count = ingest_csv(args.input, args.output)
    print(f"Wrote {count} observations to {args.output}")


if __name__ == "__main__":
    main()
