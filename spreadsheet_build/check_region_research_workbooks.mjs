import { FileBlob, SpreadsheetFile } from "@oai/artifact-tool";

for (const region of ["IN_AW_TROPICAL_SAVANNA", "IN_BWH_HOT_DESERT"]) {
  const path = `../climatekg/runtime/india_koppen/literature/${region}/research_papers.xlsx`;
  const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
  const result = await workbook.inspect({
    kind: "region",
    sheetId: "Research Papers",
    range: "F5:J6",
    include: "values,formulas",
    maxChars: 4000,
  });
  console.log(region, result.ndjson);
}
