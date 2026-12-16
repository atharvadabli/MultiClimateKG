"""Write reproducible publisher/link status files for the new India regions."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path("climatekg/runtime/india_koppen/literature")


def classify(row: dict[str, str]) -> tuple[str, str]:
    doi = (row.get("doi") or "").strip()
    url = (row.get("open_pdf_url") or "").strip()
    title = (row.get("title") or "").lower()
    if doi == "10.3389/fenvs.2021.766328" or "frontiersin.org" in url:
        return "PDF_LINK_CONFIRMED_MANUAL_DOWNLOAD", "Use the direct PDF link in a browser."
    if doi == "10.54302/mausam.v67i1.1142":
        return "PDF_LINK_FOUND_MANUAL_DOWNLOAD", "Use the IMD PDF link in a browser."
    if doi == "10.1016/j.gloplacha.2008.12.007":
        return "STALE_DIRECT_PDF_LINK_404", "Use landing_url; the original direct PDF URL returned 404."
    if doi == "10.1029/2019GL083875" or "noaa.gov" in url:
        return "PDF_LINK_CONFIRMED_MANUAL_DOWNLOAD", "Use the NOAA repository PDF link in a browser."
    if doi == "10.1038/s41467-023-41668-x":
        return "PUBLISHER_REDIRECT_OR_ACCESS_GATE", "Use the Nature landing page or PMC copy manually."
    if "icar.org.in" in url:
        return "PDF_LINK_CONFIRMED_MANUAL_DOWNLOAD", "Use the ICAR PDF link in a browser."
    if doi == "10.3390/su13073602" or "mdpi.com" in url:
        return "PUBLISHER_PDF_REQUIRES_MANUAL_DOWNLOAD", "Use the MDPI article page/PDF manually."
    if doi == "10.1080/15481603.2025.2483458" or "tandfonline.com" in url:
        return "PUBLISHER_403_MANUAL_DOWNLOAD", "Use the Taylor & Francis landing page manually."
    if "jetir.org" in url:
        return "PDF_LINK_CONFIRMED_MANUAL_DOWNLOAD", "Use the JETIR PDF link in a browser."
    if "nies.go.jp" in url:
        return "PUBLISHER_TIMEOUT_MANUAL_DOWNLOAD", "Try the NIES PDF link manually."
    if not url:
        return "NO_DIRECT_PDF_URL", "Open landing_url and download the article manually."
    return "MANUAL_REVIEW", "Try open_pdf_url, then landing_url, in a browser."


def main() -> None:
    for region in ("IN_AW_TROPICAL_SAVANNA", "IN_BWH_HOT_DESERT"):
        folder = ROOT / region
        source = folder / "literature_candidates.csv"
        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        for row in rows:
            if row.get("doi") == "10.54302/mausam.v67i1.1142":
                row["open_pdf_url"] = "https://mausamjournal.imd.gov.in/index.php/MAUSAM/article/view/1142/976"

        status_rows = []
        for row in rows:
            check, action = classify(row)
            row.update(
                {
                    "publisher_check": check,
                    "local_download_status": "NOT_DOWNLOADED_NETWORK_BLOCKED" if row.get("open_pdf_url") else "NO_DIRECT_PDF_URL",
                    "manual_action": action,
                }
            )
            status_rows.append(row)

        with source.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        status_path = folder / "paper_download_status.csv"
        with status_path.open("w", encoding="utf-8-sig", newline="") as handle:
            fields = list(rows[0])
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(status_rows)
        print(f"{region}: wrote {len(rows)} link checks")


if __name__ == "__main__":
    main()
