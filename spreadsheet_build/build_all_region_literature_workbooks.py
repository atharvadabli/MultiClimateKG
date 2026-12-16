from __future__ import annotations

import csv
import os
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


ROOT = Path(__file__).resolve().parents[1]
RUNTIME_LIT = ROOT / "climatekg" / "runtime" / "india_koppen" / "literature"
REGION_LIT = ROOT / "climatekg" / "runtime" / "india_koppen" / "regions"
REGIONS = [
    "IN_AW_TROPICAL_SAVANNA",
    "IN_BSH_SEMI_ARID",
    "IN_BWH_HOT_DESERT",
    "IN_CWA_HUMID_SUBTROPICAL",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def hyperlink(url: str, label: str) -> str:
    if not url:
        return ""
    safe = url.replace('"', '""')
    return f'=HYPERLINK("{safe}","{label}")'


def region_rows(region: str) -> list[dict[str, str]]:
    folder = RUNTIME_LIT / region
    curated = folder / "research_papers.csv"
    screening = folder / "literature_screening.csv"
    rows = read_csv(curated if curated.exists() else screening)
    for row in rows:
        row["region_id"] = region
        row["source_inventory"] = curated.name if curated.exists() else screening.name
        row["paper_status"] = row.get("link_status", "") or row.get("screening_decision", "")
        row["primary_url"] = row.get("primary_link", "") or row.get("landing_url", "")
        row["pdf_url"] = row.get("direct_pdf_url", "") or row.get("open_pdf_url", "")
        row["manual_note"] = (
            row.get("manual_action", "")
            or row.get("link_note", "")
            or row.get("relevance_note", "")
        )
    return rows


def local_files(region: str) -> list[dict[str, str]]:
    candidates = [
        RUNTIME_LIT / region / "pdfs", RUNTIME_LIT / region / "papers",
        REGION_LIT / region / "literature" / "pdfs", REGION_LIT / region / "literature" / "papers",
    ]
    files: list[dict[str, str]] = []
    seen: set[str] = set()
    for folder in candidates:
        if not folder.exists():
            continue
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.suffix.lower() == ".pdf":
                resolved = str(path.resolve())
                if resolved in seen:
                    continue
                seen.add(resolved)
                files.append({"file_name": path.name, "absolute_path": resolved, "folder": str(folder)})
    return files


def set_widths(ws, widths: dict[int, int]) -> None:
    for col, width in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = width


def style_table(ws, ref: str, name: str) -> None:
    tab = Table(displayName=name, ref=ref)
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False,
                                        showLastColumn=False, showRowStripes=True, showColumnStripes=False)
    ws.add_table(tab)


def build(region: str, output: Path) -> None:
    rows = region_rows(region)
    files = local_files(region)
    output.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    overview = wb.active
    overview.title = "Overview"
    papers = wb.create_sheet("Papers")
    local = wb.create_sheet("Local Files")
    notes = wb.create_sheet("Review Notes")

    blue = "1F4E78"
    pale = "D9EAF7"
    grey = "F2F2F2"
    thin = Side(style="thin", color="D9E2F3")

    overview.append([f"Regional literature inventory â€” {region}"])
    overview.append(["Purpose", "Manual double-check inventory for all discovered regional literature."])
    overview.append(["Paper records", len(rows)])
    overview.append(["Local PDFs found", len(files)])
    overview.append(["Source inventory", ", ".join(sorted({r["source_inventory"] for r in rows}))])
    overview.append(["Coverage note", "All records in the region's curated or screening CSV are retained; no records were filtered out."])
    overview.append(["How to use", "Use the hyperlinks in Papers, then mark your review decision in the blank Reviewer decision column."])
    overview.append([])
    overview.append(["Field", "Meaning"])
    for item in [
        ("Paper status", "Existing link/download/screening status from the repository."),
        ("Region focus", "Geographic wording supplied by the repository screening inventory."),
        ("Local file match", "Whether a PDF currently exists under this region's local papers/pdfs folders."),
        ("Reviewer decision", "Blank field for manual inclusion, exclusion, or reassignment."),
    ]:
        overview.append(list(item))
    overview.freeze_panes = "A9"
    overview["A1"].font = Font(size=15, bold=True, color=blue)
    for cell in overview[9]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=blue)
    set_widths(overview, {1: 24, 2: 110})
    for row in overview.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    headers = [
        "No.", "Paper title", "Year", "Authors", "Venue", "DOI", "Paper status",
        "Region focus", "KÃ¶ppen bucket", "LULC driver", "Climate variables",
        "Relevance note", "Primary link", "PDF link", "Search link", "Local file match",
        "Reviewer decision", "Reviewer notes", "Source inventory",
    ]
    papers.append(headers)
    for idx, row in enumerate(rows, 1):
        title = row.get("title", "")
        file_match = "Yes" if any(title.lower().split(":")[0][:35] in f["file_name"].lower() for f in files) else "Check PDF folder"
        papers.append([
            idx, title, row.get("year", ""), row.get("authors_short", ""), row.get("venue", ""),
            row.get("doi", ""), row.get("paper_status", ""), row.get("india_region_focus", ""),
            row.get("koppen_bucket", region), row.get("lulc_driver", ""), row.get("climate_variables", ""),
            row.get("relevance_note", ""), hyperlink(row.get("primary_url", ""), "Open primary"),
            hyperlink(row.get("pdf_url", ""), "Open PDF"), hyperlink(row.get("searchable_query_url", ""), "Search title"),
            file_match, "", "", row.get("source_inventory", ""),
        ])
    style_table(papers, f"A1:S{len(rows)+1}", f"{region.replace('_', '')}Papers")
    papers.freeze_panes = "A2"
    papers.auto_filter.ref = f"A1:S{len(rows)+1}"
    papers.conditional_formatting.add(f"Q2:Q{len(rows)+1}", FormulaRule(formula=["LEN(Q2)>0"], fill=PatternFill("solid", fgColor="FFF2CC")))
    set_widths(papers, {1: 6, 2: 48, 3: 8, 4: 24, 5: 30, 6: 24, 7: 25, 8: 38, 9: 26, 10: 38, 11: 34, 12: 58, 13: 15, 14: 13, 15: 14, 16: 18, 17: 18, 18: 32, 19: 24})

    local_headers = ["No.", "PDF file name", "Absolute local path", "Folder"]
    local.append(local_headers)
    for idx, item in enumerate(files, 1):
        local.append([idx, item["file_name"], item["absolute_path"], item["folder"]])
    style_table(local, f"A1:D{len(files)+1}", f"{region.replace('_', '')}LocalFiles")
    local.freeze_panes = "A2"
    set_widths(local, {1: 6, 2: 85, 3: 120, 4: 80})

    notes.append(["Manual review checklist"])
    for item in [
        "Confirm the paper actually studies or reports a mechanism relevant to this region; broad India papers may need a narrower spatial assignment.",
        "Keep papers with conditional, contradictory, seasonal, or scale-dependent findings; do not collapse these into one direction.",
        "Use Reviewer decision to record Include, Exclude, Reassign, or Needs full text.",
        "The Local Files sheet is an inventory of PDFs already present; papers without a local PDF still retain DOI, landing, and search links when available.",
        "The workbook intentionally retains every source-inventory row so the regional literature is auditable rather than silently filtered.",
    ]:
        notes.append([item])
    notes["A1"].font = Font(size=14, bold=True, color=blue)
    notes.column_dimensions["A"].width = 120
    for row in notes.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
        for row in ws.iter_rows():
            for cell in row:
                cell.border = Border(bottom=thin)
                if cell.alignment == Alignment():
                    cell.alignment = Alignment(vertical="top", wrap_text=True)

    wb.save(output)


def main() -> None:
    outputs: list[Path] = []
    for region in REGIONS:
        targets = [RUNTIME_LIT / region / "research_papers.xlsx", REGION_LIT / region / "literature" / "research_papers.xlsx"]
        built: Path | None = None
        for target in targets:
            resolved = target.resolve()
            if built is not None and resolved == built.resolve():
                continue
            build(region, target)
            built = target
            outputs.append(target)
    for path in outputs:
        wb = load_workbook(path, read_only=False, data_only=False)
        assert wb.sheetnames == ["Overview", "Papers", "Local Files", "Review Notes"]
        assert wb["Papers"].max_row >= 2
        assert wb["Papers"]["M1"].value or wb["Papers"]["N1"].value
        print(f"validated {path} | papers={wb['Papers'].max_row - 1} | local_pdfs={wb['Local Files'].max_row - 1}")


if __name__ == "__main__":
    main()

