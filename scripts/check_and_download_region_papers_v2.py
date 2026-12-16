"""Check direct PDF links and download working papers for region CSVs.

The candidate CSVs remain unchanged. Each region receives a ``papers`` folder
and a ``paper_download_status.csv`` that records successful downloads and
links requiring manual review.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path


DEFAULT_REGIONS = ("IN_AW_TROPICAL_SAVANNA", "IN_BWH_HOT_DESERT")


def safe_filename(title: str, doi: str, index: int) -> str:
    stem = re.sub(r"[^A-Za-z0-9]+", "_", title).strip("_")[:90].rstrip("_")
    suffix = re.sub(r"[^A-Za-z0-9]+", "_", doi).strip("_")[:40]
    return f"{index:02d}_{stem or 'paper'}_{suffix or 'no_doi'}.pdf"


def check_and_download(csv_path: Path, force: bool = False) -> list[dict[str, str]]:
    region_dir = csv_path.parent
    papers_dir = region_dir / "papers"
    papers_dir.mkdir(parents=True, exist_ok=True)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    results: list[dict[str, str]] = []
    for index, row in enumerate(rows, start=1):
        pdf_url = (row.get("open_pdf_url") or "").strip()
        destination = papers_dir / safe_filename(row.get("title", ""), row.get("doi", ""), index)
        result = dict(row)
        result.update(
            {
                "download_status": "NO_DIRECT_PDF_URL",
                "downloaded_file": "",
                "http_status": "",
                "download_error": "",
                "manual_action": "Open landing_url and download the article manually.",
            }
        )

        if not pdf_url:
            results.append(result)
            continue
        if destination.exists() and destination.stat().st_size > 0 and not force:
            result.update(
                {
                    "download_status": "ALREADY_DOWNLOADED",
                    "downloaded_file": str(destination.relative_to(region_dir)),
                    "manual_action": "None",
                }
            )
            results.append(result)
            continue

        request = urllib.request.Request(
            pdf_url,
            headers={"User-Agent": "Mozilla/5.0 (research-literature-check)"},
        )
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                content = response.read()
                status = str(getattr(response, "status", ""))
                content_type = (response.headers.get("Content-Type") or "").lower()
            if not content.startswith(b"%PDF"):
                raise ValueError(f"response was not a PDF (content-type: {content_type})")
            destination.write_bytes(content)
            result.update(
                {
                    "download_status": "DOWNLOADED",
                    "downloaded_file": str(destination.relative_to(region_dir)),
                    "http_status": status,
                    "manual_action": "None",
                }
            )
        except (OSError, ValueError, urllib.error.URLError) as exc:
            if destination.exists() and destination.stat().st_size == 0:
                destination.unlink()
            result.update(
                {
                    "download_status": "MANUAL_REVIEW",
                    "download_error": str(exc),
                    "manual_action": "Try the direct PDF link, then the landing_url in a browser.",
                }
            )
        results.append(result)

    status_path = region_dir / "paper_download_status.csv"
    fieldnames = list(results[0]) if results else []
    with status_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--literature-root",
        type=Path,
        default=Path("climatekg/runtime/india_koppen/literature"),
    )
    parser.add_argument("--region", action="append", dest="regions")
    parser.add_argument("--force", action="store_true", help="redownload existing PDFs")
    args = parser.parse_args()
    regions = args.regions or list(DEFAULT_REGIONS)

    total = 0
    for region in regions:
        csv_path = args.literature_root / region / "literature_candidates.csv"
        if not csv_path.exists():
            print(f"MISSING {csv_path}", file=sys.stderr)
            continue
        results = check_and_download(csv_path, force=args.force)
        counts = {
            status: sum(row["download_status"] == status for row in results)
            for status in ("DOWNLOADED", "ALREADY_DOWNLOADED", "MANUAL_REVIEW", "NO_DIRECT_PDF_URL")
        }
        total += len(results)
        print(f"{region}: " + ", ".join(f"{key.lower()}={value}" for key, value in counts.items()))
    return 0 if total else 1


if __name__ == "__main__":
    raise SystemExit(main())
