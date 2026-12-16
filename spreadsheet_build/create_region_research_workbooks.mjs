import fs from "node:fs/promises";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = "climatekg/runtime/india_koppen/literature";
const regions = ["IN_AW_TROPICAL_SAVANNA", "IN_BWH_HOT_DESERT"];
const nodePath = (value) => String(value ?? "");

function parseCsv(text) {
  const rows = [];
  let row = [];
  let cell = "";
  let quoted = false;
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    const next = text[i + 1];
    if (quoted) {
      if (ch === '"' && next === '"') { cell += '"'; i += 1; }
      else if (ch === '"') quoted = false;
      else cell += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ",") { row.push(cell); cell = ""; }
    else if (ch === "\n") { row.push(cell.replace(/\r$/, "")); rows.push(row); row = []; cell = ""; }
    else cell += ch;
  }
  if (cell.length || row.length) { row.push(cell); rows.push(row); }
  const headers = rows.shift().map((x) => x.replace(/^\uFEFF/, ""));
  return rows.map((values) => Object.fromEntries(headers.map((header, i) => [header, values[i] ?? ""])));
}

function hyperlink(url, label) {
  if (!url) return "";
  const escaped = url.replaceAll('"', '""');
  return `=HYPERLINK("${escaped}","${label}")`;
}

function rowsForWorkbook(rows) {
  const headers = [
    "No.", "Paper title", "Year", "DOI", "Link status",
    "Primary link", "Primary URL", "PDF link", "PDF URL",
    "Landing page", "Landing URL", "Download status", "Manual note",
  ];
  const data = rows.map((row, index) => [
    index + 1,
    nodePath(row.title),
    nodePath(row.year),
    nodePath(row.doi),
    nodePath(row.link_status),
    hyperlink(row.primary_link, "Open primary link"),
    nodePath(row.primary_link),
    hyperlink(row.direct_pdf_url, "Open PDF"),
    nodePath(row.direct_pdf_url),
    hyperlink(row.landing_url, "Open landing page"),
    nodePath(row.landing_url),
    nodePath(row.local_download_status),
    nodePath(row.link_note || row.manual_action),
  ]);
  return { headers, data };
}

async function buildRegion(region) {
  const folder = `${root}/${region}`;
  const csvText = await fs.readFile(`${folder}/research_papers.csv`, "utf8");
  const rows = parseCsv(csvText.replace(/^\uFEFF/, ""));
  const { headers, data } = rowsForWorkbook(rows);
  const workbook = Workbook.create();
  const sheet = workbook.worksheets.add("Research Papers");
  sheet.showGridLines = false;
  sheet.getRange("A1:M1").merge();
  sheet.getRange("A1").values = [[`${region} research papers`]];
  sheet.getRange("A2:M2").merge();
  sheet.getRange("A2").values = [["Click the link cells. If a PDF is blocked, use the primary link or landing page and download manually."]];
  sheet.getRange("A4:M4").values = [headers];
  if (data.length) sheet.getRange(`A5:M${data.length + 4}`).values = data;
  sheet.getRange(`A4:M${data.length + 4}`).format.font = { name: "Arial", size: 10, color: "#1F2937" };
  sheet.getRange("A1").format.font = { name: "Arial", size: 14, bold: true, color: "#1F2937" };
  sheet.getRange("A2").format.font = { name: "Arial", size: 10, italic: true, color: "#4B5563" };
  sheet.getRange("A4:M4").format = {
    fill: "#1F4E78",
    font: { name: "Arial", size: 10, bold: true, color: "#FFFFFF" },
    wrapText: true,
    verticalAlignment: "center",
    horizontalAlignment: "center",
  };
  sheet.getRange(`A4:M${data.length + 4}`).format.borders = { preset: "all", style: "thin", color: "#D9E2F3" };
  sheet.getRange(`F5:F${data.length + 4}`).format.font = { name: "Arial", size: 10, color: "#0563C1", underline: "single" };
  sheet.getRange(`H5:H${data.length + 4}`).format.font = { name: "Arial", size: 10, color: "#0563C1", underline: "single" };
  sheet.getRange(`J5:J${data.length + 4}`).format.font = { name: "Arial", size: 10, color: "#0563C1", underline: "single" };
  sheet.getRange(`B5:B${data.length + 4}`).format.wrapText = true;
  sheet.getRange(`M5:M${data.length + 4}`).format.wrapText = true;
  sheet.getRange(`A1:M${data.length + 4}`).format.verticalAlignment = "center";
  sheet.getRange("A:A").format.columnWidth = 6;
  sheet.getRange("B:B").format.columnWidth = 42;
  sheet.getRange("C:C").format.columnWidth = 9;
  sheet.getRange("D:D").format.columnWidth = 23;
  sheet.getRange("E:E").format.columnWidth = 28;
  sheet.getRange("F:F").format.columnWidth = 19;
  sheet.getRange("G:G").format.columnWidth = 42;
  sheet.getRange("H:H").format.columnWidth = 12;
  sheet.getRange("I:I").format.columnWidth = 42;
  sheet.getRange("J:J").format.columnWidth = 20;
  sheet.getRange("K:K").format.columnWidth = 42;
  sheet.getRange("L:L").format.columnWidth = 28;
  sheet.getRange("M:M").format.columnWidth = 44;
  sheet.getRange(`A5:A${data.length + 4}`).format.horizontalAlignment = "center";
  sheet.freezePanes.freezeRows(4);
  sheet.tables.add(`A4:M${data.length + 4}`, true, `${region.replaceAll("_", "")}PapersTable`);
  workbook.recalculate();
  const inspected = await workbook.inspect({ kind: "table", sheetId: "Research Papers", range: `A1:M8`, include: "values,formulas", tableMaxRows: 8, tableMaxCols: 13, maxChars: 6000 });
  console.log(`${region} inspection`, inspected.ndjson);
  const preview = await workbook.render({ sheetName: "Research Papers", autoCrop: "all", scale: 1, format: "png" });
  await fs.writeFile(`${folder}/research_papers_preview.png`, new Uint8Array(await preview.arrayBuffer()));
  const xlsx = await SpreadsheetFile.exportXlsx(workbook);
  await xlsx.save(`${folder}/research_papers.xlsx`);
}

for (const region of regions) await buildRegion(region);

