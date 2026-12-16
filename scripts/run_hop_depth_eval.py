from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from climatekg.ollama import OllamaClient
from climatekg.parquet_graph import ParquetGraph
from climatekg.query import run_query


def questions(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    return data.get("queries", [])


def main() -> None:
    parser = argparse.ArgumentParser(description="Run answer-generation ablations at 0/1/2/full mechanism-hop depth.")
    parser.add_argument("--region", choices=("CWA", "BSH"), default="CWA")
    parser.add_argument("--graph-root", type=Path, default=Path("climatekg/runtime/india_koppen/graphs"))
    parser.add_argument("--query-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("climatekg/runtime/evaluation/hop_depth"))
    parser.add_argument("--query-id", action="append", default=[])
    parser.add_argument("--limit", type=int, default=1)
    parser.add_argument("--depth", type=int, action="append", default=[0, 1, 2])
    args = parser.parse_args()
    region_id = "IN_CWA_HUMID_SUBTROPICAL" if args.region == "CWA" else "IN_BSH_SEMI_ARID"
    graph_root = args.graph_root / region_id / "parquet_graph"
    graph = ParquetGraph(graph_root)
    papers = graph.read_corpus()
    indexes = graph.read_indexes()
    selected = [row for row in questions(args.query_file) if not args.query_id or row.get("query_id") in args.query_id][: args.limit]
    client = OllamaClient()
    for row in selected:
        for depth in dict.fromkeys(args.depth):
            query_id = f"{row['query_id']}__{depth}hop"
            run_query(row["query"], query_id, papers, args.output / args.region, client=client, indexes=indexes, max_mechanism_hops=depth)
        run_query(row["query"], f"{row['query_id']}__full", papers, args.output / args.region, client=client, indexes=indexes, max_mechanism_hops=None)
        print(json.dumps({"region": args.region, "query_id": row["query_id"], "depths": [*dict.fromkeys(args.depth), "full"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
