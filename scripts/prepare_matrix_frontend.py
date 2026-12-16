"""Build the standalone matrix frontend data file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from build_matrix_dashboard import build


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare matrix_frontend/comparison_data.json.")
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("matrix_frontend/comparison_data.json"))
    args = parser.parse_args()
    data = build(args.run_root, args.output)
    print(json.dumps({"output": str(args.output), "query_count": data["query_count"], "matrix_matches": data["matrix_matches"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
