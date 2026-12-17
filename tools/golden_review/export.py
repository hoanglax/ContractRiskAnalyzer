"""Export latest reviews as CSV or JSON."""
import argparse
import json
from pathlib import Path

from review import Store, export_csv, export_rows, load_inputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--proposed", action="store_true", help="Include eligible cases only.")
    args = parser.parse_args()
    suffix = args.output.suffix.lower()
    if suffix not in {".csv", ".json"}:
        parser.error("Output filename must end in .csv or .json.")
    rows = export_rows(Store(load_inputs()), args.proposed)
    with args.output.open("x", encoding="utf-8-sig" if suffix == ".csv" else "utf-8", newline="") as stream:
        stream.write(export_csv(rows) if suffix == ".csv" else json.dumps(rows, ensure_ascii=False, indent=2))
    print(f"Exported {len(rows)} review records for {len({row['case_id'] for row in rows})} cases.")


if __name__ == "__main__":
    main()
