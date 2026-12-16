"""Add native Excel hyperlinks to workbooks created by artifact-tool.

The workbook builder keeps the raw URLs in adjacent columns. This post-process
adds real worksheet hyperlinks so Excel opens the link when the label is
clicked, without relying on the unsupported HYPERLINK formula.
"""

from __future__ import annotations

import csv
import shutil
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
ET.register_namespace("", NS_MAIN)
ET.register_namespace("r", NS_REL)


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def set_inline_text(cell: ET.Element, text: str) -> None:
    for child in list(cell):
        cell.remove(child)
    cell.set("t", "inlineStr")
    inline = ET.SubElement(cell, f"{{{NS_MAIN}}}is")
    value = ET.SubElement(inline, f"{{{NS_MAIN}}}t")
    value.text = text


def patch_workbook(xlsx_path: Path, csv_path: Path) -> None:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    temp_path = xlsx_path.with_suffix(".tmp.xlsx")
    with zipfile.ZipFile(xlsx_path, "r") as source, zipfile.ZipFile(temp_path, "w", zipfile.ZIP_DEFLATED) as target:
        sheet_xml = ET.fromstring(source.read("xl/worksheets/sheet1.xml"))
        rels_xml = ET.fromstring(source.read("xl/worksheets/_rels/sheet1.xml.rels"))
        existing_ids = [rel.get("Id", "") for rel in rels_xml]
        next_id = 1
        hyperlinks = []

        rows_by_number = {
            int(row.get("r")): row
            for row in sheet_xml.find(f"{{{NS_MAIN}}}sheetData")
            if local(row.tag) == "row" and row.get("r", "").isdigit()
        }
        link_columns = (
            ("F", "primary_link", "Open primary link"),
            ("H", "direct_pdf_url", "Open PDF"),
            ("J", "landing_url", "Open landing page"),
        )
        for data_index, row_data in enumerate(rows, start=5):
            row_element = rows_by_number.get(data_index)
            if row_element is None:
                continue
            cells = {cell.get("r", ""): cell for cell in row_element if local(cell.tag) == "c"}
            for column, field, label in link_columns:
                url = (row_data.get(field) or "").strip()
                cell = cells.get(f"{column}{data_index}")
                if not url or cell is None:
                    continue
                while f"rId{next_id}" in existing_ids:
                    next_id += 1
                rel_id = f"rId{next_id}"
                next_id += 1
                relationship = ET.SubElement(rels_xml, f"{{{NS_PKG_REL}}}Relationship")
                relationship.set("Id", rel_id)
                relationship.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink")
                relationship.set("Target", url)
                relationship.set("TargetMode", "External")
                hyperlink = {"ref": f"{column}{data_index}", f"{{{NS_REL}}}id": rel_id, "display": label}
                hyperlinks.append(hyperlink)
                set_inline_text(cell, label)

        old_hyperlinks = sheet_xml.find(f"{{{NS_MAIN}}}hyperlinks")
        if old_hyperlinks is not None:
            sheet_xml.remove(old_hyperlinks)
        if hyperlinks:
            hyperlink_container = ET.Element(f"{{{NS_MAIN}}}hyperlinks")
            for attributes in hyperlinks:
                ET.SubElement(hyperlink_container, f"{{{NS_MAIN}}}hyperlink", attributes)
            sheet_data = sheet_xml.find(f"{{{NS_MAIN}}}sheetData")
            insert_at = list(sheet_xml).index(sheet_data) + 1
            sheet_xml.insert(insert_at, hyperlink_container)

        replacements = {
            "xl/worksheets/sheet1.xml": ET.tostring(sheet_xml, encoding="utf-8", xml_declaration=True),
            "xl/worksheets/_rels/sheet1.xml.rels": ET.tostring(rels_xml, encoding="utf-8", xml_declaration=True),
        }
        for item in source.infolist():
            target.writestr(item, replacements.get(item.filename, source.read(item.filename)))
    temp_path.replace(xlsx_path)


def main() -> None:
    root = Path("climatekg/runtime/india_koppen/literature")
    for region in ("IN_AW_TROPICAL_SAVANNA", "IN_BWH_HOT_DESERT"):
        folder = root / region
        patch_workbook(folder / "research_papers.xlsx", folder / "research_papers.csv")
        print(f"{region}: added native Excel hyperlinks")


if __name__ == "__main__":
    main()
