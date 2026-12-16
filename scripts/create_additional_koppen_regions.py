from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.check_and_download_region_papers_v2 import check_and_download  # noqa: E402
from spreadsheet_build.build_all_region_literature_workbooks import build  # noqa: E402


FIELDS = [
    "selected", "priority", "title", "year", "authors_short", "venue", "doi",
    "landing_url", "open_pdf_url", "searchable_query_url", "india_region_focus",
    "koppen_bucket", "lulc_driver", "climate_variables", "relevance_note",
    "screening_decision",
]


def paper(priority, title, year, authors, venue, doi, landing, pdf, focus, bucket, driver, variables, note):
    query = "https://scholar.google.com/scholar?q=" + "+".join(title.split())
    return {
        "selected": "", "priority": priority, "title": title, "year": str(year),
        "authors_short": authors, "venue": venue, "doi": doi, "landing_url": landing,
        "open_pdf_url": pdf, "searchable_query_url": query, "india_region_focus": focus,
        "koppen_bucket": bucket, "lulc_driver": driver, "climate_variables": variables,
        "relevance_note": note, "screening_decision": "MANUAL_REVIEW",
    }


REGIONS = {
    "IN_AM_TROPICAL_MONSOON": [
        paper("high", "Assessing the impact of land-use and land-cover changes on the climate over India using a regional climate model (RegCM4)", 2021, "Sridhara Nayak; Manabottom Mandal; Suman Maity", "Climate Research", "10.3354/cr01666", "https://doi.org/10.3354/cr01666", "https://www.int-res.com/fileadmin/articles/cr_oa/c085p001.pdf", "South peninsular India, Western Ghats and west-central India", "IN_AM_TROPICAL_MONSOON", "LULC conversion; forest/agriculture change", "temperature; precipitation; humidity; ET; sensible heat", "Direct India-wide regional-model evidence; retain only grid cells overlapping the Am bucket during extraction."),
        paper("high", "Quantifying Temperature and Precipitation Change Caused by Land Cover Change: A Case Study of India Using the WRF Model", 2021, "Preet Lal; Ankit Shekhar; Amit Kumar", "Frontiers in Environmental Science", "10.3389/fenvs.2021.766328", "https://doi.org/10.3389/fenvs.2021.766328", "https://www.frontiersin.org/journals/environmental-science/articles/10.3389/fenvs.2021.766328/pdf", "Western Ghats, peninsular India and India-wide LULCC signals", "IN_AM_TROPICAL_MONSOON", "forest loss; grassland-to-cropland; vegetation change", "temperature; precipitation; ET; water vapor", "Direct WRF mechanism candidate; spatially verify Western Ghats and peninsular cells."),
        paper("high", "Land-use and land-cover change in Western Ghats of India", 2016, "Manish P. Kale et al.", "Environmental Monitoring and Assessment", "10.1007/s10661-016-5369-1", "https://doi.org/10.1007/s10661-016-5369-1", "", "Western Ghats", "IN_AM_TROPICAL_MONSOON", "forest loss; plantation/agriculture expansion", "land cover; vegetation; forest distribution", "Regional LULC-transition paper; useful for transitions and context, not automatically an atmospheric causal finding."),
        paper("high", "Hydrological impacts of climate and land-use change in Western Ghats, India", 2022, "", "Regional Environmental Change", "10.1007/s10113-022-01879-2", "https://doi.org/10.1007/s10113-022-01879-2", "", "Western Ghats river basin", "IN_AM_TROPICAL_MONSOON", "forest-to-built-up; land-use change", "rainfall; runoff; ET; soil moisture", "Direct Western Ghats hydrology/LULC evidence; preserve modeled versus observed distinctions."),
        paper("high", "Evaluation of hydrological responses to decadal variability of land use/land cover patterns in tropical river basin of the Western Ghats, Southern India", 2026, "", "Geocarto International", "10.1080/10106049.2026.2694897", "https://doi.org/10.1080/10106049.2026.2694897", "", "Tropical river basin, Western Ghats, southern India", "IN_AM_TROPICAL_MONSOON", "urbanization; vegetation loss; land sealing", "soil moisture; ET; runoff; temperature; rainfall", "Recent regional study; use as candidate evidence and manually verify publication/full-text status."),
        paper("high", "Analysis of observed soil moisture patterns under different land covers in Western Ghats, India", 2011, "", "Journal of Hydrology", "", "https://www.sciencedirect.com/science/article/abs/pii/S0022169410007481", "", "Western Ghats humid tropical region", "IN_AM_TROPICAL_MONSOON", "forest; plantation; agricultural land cover", "soil moisture; land-surface hydrology", "Direct land-cover comparison; useful for soil-moisture Contexts even if no atmospheric outcome is claimed."),
        paper("medium", "The dynamic and thermodynamic structure of the monsoon over southern India: New observations from the INCOMPASS IOP", 2020, "Fletcher et al.", "Quarterly Journal of the Royal Meteorological Society", "10.1002/qj.3439", "https://doi.org/10.1002/qj.3439", "", "Southern India and Western Ghats monsoon environment", "IN_AM_TROPICAL_MONSOON", "land-surface and terrain controls as observational context", "monsoon rainfall; convection; wind; thermodynamics", "Mechanism/context paper; not a LULC-change study, but important for monsoon transfer conditions."),
        paper("medium", "Investigating the impact of land-use land-cover change on Indian climate", 2016, "", "Hydrology and Earth System Sciences", "10.5194/hess-20-1765-2016", "https://doi.org/10.5194/hess-20-1765-2016", "https://hess.copernicus.org/articles/20/1765/2016/hess-20-1765-2016.pdf", "India-wide; south peninsular and central India signals", "IN_AM_TROPICAL_MONSOON", "LULC change; forest/crop conversion", "temperature; precipitation; extreme precipitation", "India-wide modeling study; assign only supported regional cells."),
        paper("medium", "Choice of Irrigation Water Management Practice Affects Indian Summer Monsoon Rainfall and Its Extremes", 2019, "Anjana Devanand et al.", "Geophysical Research Letters", "10.1029/2019GL083875", "https://doi.org/10.1029/2019GL083875", "https://repository.library.noaa.gov/view/noaa/59653/noaa_59653_DS1.pdf", "Central India rainfall response; broader monsoon domain", "IN_AM_TROPICAL_MONSOON", "irrigation practice; paddy cultivation", "precipitation; extremes; monsoon circulation", "Retain for central-India/monsoon teleconnection evidence; do not treat as uniformly local to every Am cell."),
        paper("medium", "River interlinking alters land-atmosphere feedback and changes the Indian summer monsoon", 2023, "Tejasvi Chauhan et al.", "Nature Communications", "10.1038/s41467-023-41668-x", "https://doi.org/10.1038/s41467-023-41668-x", "https://www.nature.com/articles/s41467-023-41668-x.pdf", "Indian river basins; central and peninsular India", "IN_AM_TROPICAL_MONSOON", "water transfer; irrigation; soil-moisture change", "precipitation; ET; soil moisture; monsoon feedback", "Cross-basin mechanism candidate; preserve its remote/spatial transfer conditions."),
    ],
    "IN_CWB_CWC_HIGHLAND": [
        paper("high", "Climate-driven acceleration in forest evapotranspiration fuelling extreme rainfall events in the Himalaya", 2021, "", "Environmental Research Letters", "10.1088/1748-9326/ac14ed", "https://doi.org/10.1088/1748-9326/ac14ed", "https://iopscience.iop.org/article/10.1088/1748-9326/ac14ed/pdf", "Central Himalaya and Himalayan forest belt", "IN_CWB_CWC_HIGHLAND", "forest greening; vegetation change", "ET; extreme rainfall; atmospheric moisture", "Direct land-atmosphere/forest-ET evidence; preserve seasonal and elevation conditions."),
        paper("high", "Investigating Land-Atmosphere Interactions in the North West Himalaya Through Recycled Precipitation: Seasonal Dynamics, Trends, and Topographic Impacts", 2025, "Navale et al.", "Journal of Geophysical Research: Atmospheres", "10.1029/2025JD043581", "https://doi.org/10.1029/2025JD043581", "", "Northwest Himalaya", "IN_CWB_CWC_HIGHLAND", "vegetation/land-surface moisture; topography", "recycled precipitation; ET; moisture transport", "Direct regional mechanism paper; keep moisture-recycling relations distinct from simple wind-sector transfer."),
        paper("high", "Quantifying Temperature and Precipitation Change Caused by Land Cover Change: A Case Study of India Using the WRF Model", 2021, "Preet Lal; Ankit Shekhar; Amit Kumar", "Frontiers in Environmental Science", "10.3389/fenvs.2021.766328", "https://doi.org/10.3389/fenvs.2021.766328", "https://www.frontiersin.org/journals/environmental-science/articles/10.3389/fenvs.2021.766328/pdf", "Western and eastern Himalaya", "IN_CWB_CWC_HIGHLAND", "forest loss; grassland-to-cropland; vegetation change", "temperature; precipitation; ET; water vapor", "Direct India-wide WRF results mention Himalayan changes; spatially map only supported cells."),
        paper("high", "Investigating the impact of land-use land-cover change on Indian climate", 2016, "", "Hydrology and Earth System Sciences", "10.5194/hess-20-1765-2016", "https://doi.org/10.5194/hess-20-1765-2016", "https://hess.copernicus.org/articles/20/1765/2016/hess-20-1765-2016.pdf", "Northeast and Himalayan India signals", "IN_CWB_CWC_HIGHLAND", "LULC change; forest/crop conversion", "temperature; precipitation; extreme precipitation", "Broad model evidence; retain study-scale limitations and regional overlap notes."),
        paper("medium", "Spatio-temporal variation of land surface temperature and temperature lapse rate over mountainous Kashmir Himalaya", 2021, "", "Scientific Reports", "10.1038/s41598-021-03805-8", "https://doi.org/10.1038/s41598-021-03805-8", "", "Kashmir Himalaya", "IN_CWB_CWC_HIGHLAND", "land-cover and elevation contrasts", "land surface temperature; lapse rate; elevation", "Useful highland thermal-context paper; not automatically a causal LULC finding."),
        paper("medium", "Hydrological modeling for rainfall–runoff assessment in a sub-himalayan catchment using a distributed MIKE SHE/MIKE+ model", 2024, "", "Water Practice & Technology", "10.2166/wpt.2024.158", "https://doi.org/10.2166/wpt.2024.158", "", "Northwest Himalaya, Gambhar catchment", "IN_CWB_CWC_HIGHLAND", "land cover; soil and watershed management", "precipitation; ET; runoff; soil", "Catchment context and hydrologic response evidence; preserve model inputs versus causal claims."),
        paper("medium", "Variations in Soil Organic Carbon Stocks under Different Land-Use Categories in Subtropical Ecosystems of Kashmir", 2021, "", "Forest Science", "10.1093/forsci/fxab028", "https://doi.org/10.1093/forsci/fxab028", "", "Subtropical Himalayan foothills, Kashmir", "IN_CWB_CWC_HIGHLAND", "forest; agriculture; barren land", "soil carbon; vegetation; altitude; soil properties", "Land-use/context paper for highland soil and vegetation states; not an atmospheric finding by itself."),
        paper("medium", "Multi-Sensor Land-Use and Land-Cover Mapping Using Synthetic Aperture Radar and Optical Data over the Himalayan Foothills", 2026, "Pooja Joshi; Neelam Sharma; Ashutosh Bhatt", "International Journal of Environmental Impacts", "10.56578/ijei090403", "https://doi.org/10.56578/ijei090403", "", "Himalayan foothills", "IN_CWB_CWC_HIGHLAND", "forest; agriculture; built-up and other LULC classes", "land cover; NDVI; terrain", "Recent mapping paper; useful for regional State/Context inventory and manual full-text review."),
        paper("medium", "Machine learning based land use land cover analysis and prediction in Google Earth Engine towards achieving sustainable development in Indian Western Himalayan region", 2026, "", "Discover Sustainability", "10.1007/s43621-026-02924-4", "https://doi.org/10.1007/s43621-026-02924-4", "", "Indian Western Himalaya", "IN_CWB_CWC_HIGHLAND", "LULC change; urban/agriculture/forest transitions", "land cover; vegetation; terrain", "Regional LULC evidence; use for transitions and context, not as direct atmospheric causality."),
        paper("medium", "Assessing the impact of land-use and land-cover changes on the climate over India using a regional climate model (RegCM4)", 2021, "Sridhara Nayak; Manabottom Mandal; Suman Maity", "Climate Research", "10.3354/cr01666", "https://doi.org/10.3354/cr01666", "https://www.int-res.com/fileadmin/articles/cr_oa/c085p001.pdf", "Northeast and Himalayan India signals", "IN_CWB_CWC_HIGHLAND", "LULC conversion; forest/agriculture change", "temperature; precipitation; ET; sensible heat", "India-wide regional-model evidence; extract only the cells relevant to highland classes."),
    ],
    "IN_D_ET_HIGH_HIMALAYA": [
        paper("high", "Groundwater scenario under climate change and anthropogenic stress in Ladakh Himalaya, India", 2024, "", "Journal of Water and Climate Change", "10.2166/wcc.2024.307", "https://doi.org/10.2166/wcc.2024.307", "", "Leh/Ladakh cold-arid highlands", "IN_D_ET_HIGH_HIMALAYA", "built-up growth; irrigated agriculture; groundwater use", "groundwater; soil; land cover; temperature; water availability", "Direct Ladakh land-water-management evidence; preserve uncertainty in groundwater scenarios."),
        paper("high", "Land Use and Land Cover Change Detection Using Remote Sensing in the Trans Himalayan Region of Ladakh, India", 2022, "A. Bhasin; P. Dolker; P. Raina; S. Ghosal", "ECS Transactions", "10.1149/10701.2985ecst", "https://doi.org/10.1149/10701.2985ecst", "", "Trans-Himalayan Ladakh", "IN_D_ET_HIGH_HIMALAYA", "built-up; agriculture; wetland; range and snow/glacier change", "land cover; snow/glacier; vegetation; water bodies", "Direct LULC-transition paper; useful for state/transition extraction and regional provenance."),
        paper("high", "Spatiotemporal quantification of key environmental changes in Stok and Kang Yatze regions of Ladakh Himalaya, India", 2022, "", "Geocarto International", "10.1080/10106049.2022.2060312", "https://doi.org/10.1080/10106049.2022.2060312", "", "Stok and Kang Yatze, Ladakh Himalaya", "IN_D_ET_HIGH_HIMALAYA", "vegetation loss; built-up expansion; glacier and lake change", "glacier; vegetation; built-up; lakes; climate change", "Direct high-altitude environmental-change evidence; retain its local-study scale."),
        paper("high", "Multitemporal glacier inventory revealing four decades of glacier changes in the Ladakh region", 2022, "", "Earth System Science Data", "10.5194/essd-14-4171-2022", "https://doi.org/10.5194/essd-14-4171-2022", "https://essd.copernicus.org/articles/14/4171/2022/essd-14-4171-2022.pdf", "Ladakh region", "IN_D_ET_HIGH_HIMALAYA", "cryosphere change; glacier retreat", "glacier area; snow/ice; water resources; climate", "Direct cryosphere-state evidence relevant to high-Himalaya land-water interactions."),
        paper("high", "Four decades of glacier changes in Karzok, Ladakh regulated by climatic and non-climatic drivers (1980–2023)", 2026, "", "Global and Planetary Change", "10.1016/j.gloplacha.2025.105275", "https://doi.org/10.1016/j.gloplacha.2025.105275", "", "Karzok Range, Ladakh", "IN_D_ET_HIGH_HIMALAYA", "glacier change; terrain and non-climatic controls", "temperature; precipitation; glacier area; topography", "Recent regional cryosphere paper; manually verify full text and indexing suitability."),
        paper("high", "Influence of vegetation and land use on soil organic carbon (SOC) and nutrient status in the cold, arid climate of Ladakh Trans-Himalayan region, India", 2021, "", "", "", "https://doaj.org/article/f33c6aeb9e7f41c783761b2519ee7e10", "", "Trans-Himalayan Ladakh", "IN_D_ET_HIGH_HIMALAYA", "vegetation; grazing/agriculture; land-use conversion", "soil carbon; nutrients; vegetation; aridity", "Direct cold-arid land-use evidence; metadata and full text require manual verification."),
        paper("high", "Hydrochemical and quality assessment of irrigation water at the trans-himalayan high-altitude regions of Leh, Ladakh, India", 2022, "", "Applied Water Science", "10.1007/s13201-022-01716-1", "https://doi.org/10.1007/s13201-022-01716-1", "", "Leh, Ladakh", "IN_D_ET_HIGH_HIMALAYA", "irrigation; agriculture; groundwater and canal water", "water quality; soil; agriculture; temperature", "Direct irrigation and land-water context; useful for intervention/state facets."),
        paper("medium", "Changing Land Use and Water Management in a Ladakhi Village of Northern India", 2015, "", "Procedia Environmental Sciences", "", "https://pas.cseas.kyoto-u.ac.jp/member_gyoseki/takeda/procedia2015.pdf", "https://pas.cseas.kyoto-u.ac.jp/member_gyoseki/takeda/procedia2015.pdf", "Ladakhi village; northern India", "IN_D_ET_HIGH_HIMALAYA", "irrigation; agro-silvo-pastoralism; land-use change", "snow-fed streams; water management; agriculture", "Open proceedings paper; preserve village scale and reported water-management conditions."),
        paper("medium", "Land Use Dynamics and Challenges in Leh District: A Temporal Analysis of Recent Three Decades", 2025, "M. K. Gaur; R. K. Goyal", "Annals of Arid Zone", "10.56093/aaz.v64i4.168830", "https://doi.org/10.56093/aaz.v64i4.168830", "", "Leh District, Ladakh", "IN_D_ET_HIGH_HIMALAYA", "agriculture; settlement; tourism; land-use change", "land use; food security; cold-arid environment", "Direct recent Ladakh land-use paper; manually verify full text and extracted findings."),
        paper("medium", "Sedimentation, tectonics and climate in Ladakh, NW Trans-Himalaya—with a special reference to Late Quaternary Period", 2022, "", "Geosystems and Geoenvironment", "10.1016/j.geogeo.2022.100031", "https://doi.org/10.1016/j.geogeo.2022.100031", "", "Ladakh, NW Trans-Himalaya", "IN_D_ET_HIGH_HIMALAYA", "cryosphere; geomorphology; climate and landscape processes", "climate; glacier; snow; geomorphology; moisture barrier", "Context/mechanism paper for terrain and cryosphere conditions; not a direct intervention study."),
        paper("medium", "Assessing soil erosion risk in the Trans Himalayan range of Ladakh: Implications of climate change and agricultural expansion", 2026, "Sumira Nazir Zaz et al.", "Quaternary International", "10.1016/j.quaint.2026.110123", "https://doi.org/10.1016/j.quaint.2026.110123", "", "Trans-Himalayan Ladakh", "IN_D_ET_HIGH_HIMALAYA", "agricultural expansion; land-cover change", "soil erosion; precipitation; NDVI; slope; land cover", "Recent spatial risk study; manually verify publication and keep modeled risk separate from observed findings."),
    ],
}


def write_candidates(folder: Path, rows: list[dict[str, str]]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "literature_candidates.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def write_region_structure(region: str, bucket: str) -> Path:
    literature = ROOT / "climatekg" / "runtime" / "india_koppen" / "literature" / region
    region_root = ROOT / "climatekg" / "runtime" / "india_koppen" / "regions" / region
    for path in [literature / "papers", region_root / "graph", region_root / "runs", region_root / "frontend"]:
        path.mkdir(parents=True, exist_ok=True)
    (region_root / "README.md").write_text(
        f"# {region}\n\nKoppen classes: {bucket}\n\nLiterature corpus and regional workbook are prepared. Indexing and graph materialization can run after manual paper review.\n",
        encoding="utf-8",
    )
    (region_root / "graph" / "README.md").write_text(f"# {region} graph\n\nKoppen classes: {bucket}\n\nSTATUS: literature prepared; graph pending indexing.\n", encoding="utf-8")
    (region_root / "runs" / "README.md").write_text(f"# {region} runs\n\nQuery runs begin after graph indexing.\n", encoding="utf-8")
    (region_root / "frontend" / "README.md").write_text(f"# {region} frontend\n\nAdd the response frontend after the first query run.\n", encoding="utf-8")
    return literature


def main() -> None:
    for region, rows in REGIONS.items():
        bucket = {"IN_AM_TROPICAL_MONSOON": "Am", "IN_CWB_CWC_HIGHLAND": "Cwb/Cwc", "IN_D_ET_HIGH_HIMALAYA": "D*/ET/EF"}[region]
        folder = write_region_structure(region, bucket)
        write_candidates(folder, rows)
        check_and_download(folder / "literature_candidates.csv")
        status_rows = list(csv.DictReader((folder / "paper_download_status.csv").open("r", encoding="utf-8-sig", newline="")))
        with (folder / "research_papers.csv").open("w", encoding="utf-8-sig", newline="") as handle:
            fields = ["region_id", "title", "year", "authors_short", "venue", "doi", "landing_url", "direct_pdf_url", "link_status", "downloaded_file", "manual_action", "primary_link", "primary_link_type", "link_note"]
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            for row in status_rows:
                writer.writerow({
                    "region_id": region, "title": row.get("title", ""), "year": row.get("year", ""),
                    "authors_short": row.get("authors_short", ""), "venue": row.get("venue", ""),
                    "doi": row.get("doi", ""), "landing_url": row.get("landing_url", ""),
                    "direct_pdf_url": row.get("open_pdf_url", ""), "link_status": row.get("download_status", ""),
                    "downloaded_file": row.get("downloaded_file", ""), "manual_action": row.get("manual_action", ""),
                    "primary_link": row.get("landing_url", ""), "primary_link_type": "LANDING_PAGE",
                    "link_note": row.get("download_error", ""),
                })
        build(region, folder / "research_papers.xlsx")
        print(f"{region}: candidates={len(rows)}")


if __name__ == "__main__":
    main()
