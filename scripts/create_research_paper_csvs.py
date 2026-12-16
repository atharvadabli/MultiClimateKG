"""Create simple, manually usable research-paper CSVs for two regions."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path("climatekg/runtime/india_koppen/literature")
REGIONS = ("IN_AW_TROPICAL_SAVANNA", "IN_BWH_HOT_DESERT")
FIELDS = (
    "region_id",
    "title",
    "year",
    "authors_short",
    "venue",
    "doi",
    "landing_url",
    "direct_pdf_url",
    "link_status",
    "downloaded_file",
    "manual_action",
)


def main() -> None:
    for region in REGIONS:
        folder = ROOT / region
        source = folder / "paper_download_status.csv"
        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))

        output_rows = []
        for row in rows:
            output_rows.append(
                {
                    "region_id": region,
                    "title": row.get("title", ""),
                    "year": row.get("year", ""),
                    "authors_short": row.get("authors_short", ""),
                    "venue": row.get("venue", ""),
                    "doi": row.get("doi", ""),
                    "landing_url": row.get("landing_url", ""),
                    "direct_pdf_url": row.get("open_pdf_url", ""),
                    "link_status": row.get("publisher_check", ""),
                    "downloaded_file": row.get("downloaded_file", ""),
                    "manual_action": row.get("manual_action", ""),
                }
            )

        output = folder / "research_papers.csv"
        with output.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(output_rows)
        print(f"{region}: wrote {output}")


if __name__ == "__main__":
    main()
