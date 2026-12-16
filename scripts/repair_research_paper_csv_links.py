"""Replace unreliable PDF endpoints with one stable primary link per paper."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path("climatekg/runtime/india_koppen/literature")


LINKS = {
    "IN_AW_TROPICAL_SAVANNA": {
        "10.3389/fenvs.2021.766328": ("https://www.frontiersin.org/journals/environmental-science/articles/10.3389/fenvs.2021.766328/pdf", "PDF", "Confirmed direct PDF."),
        "10.1175/2010JCLI3779.1": ("https://journals.ametsoc.org/view/journals/clim/24/1/2010jcli3779.1.xml", "ARTICLE_PAGE", "Use the article page; no stable open PDF was found."),
        "10.54302/mausam.v67i1.1142": ("https://mausamjournal.imd.gov.in/index.php/MAUSAM/article/view/1142/976", "PDF", "IMD PDF route."),
        "10.1002/qj.3538": ("https://doi.org/10.1002/qj.3538", "DOI_PAGE", "Use the DOI landing page."),
        "10.1029/2006GL026550": ("https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2006GL026550", "ARTICLE_PAGE", "Use the Wiley article page."),
        "10.1016/j.gloplacha.2008.12.007": ("https://www.sciencedirect.com/science/article/abs/pii/S0921818108002087", "ARTICLE_PAGE", "Replaced stale faculty PDF URL with the ScienceDirect article page."),
        "10.1175/JCLI-D-17-0762.1": ("https://journals.ametsoc.org/view/journals/clim/31/21/jcli-d-17-0762.1.xml", "ARTICLE_PAGE", "Use the AMS article page."),
        "10.1029/2019GL083875": ("https://repository.library.noaa.gov/view/noaa/59653", "REPOSITORY_PAGE", "NOAA repository page; PDF is available there."),
        "10.5194/asr-6-161-2011": ("https://asr.copernicus.org/articles/6/161/2011/asr-6-161-2011.pdf", "PDF", "Confirmed open-access Copernicus PDF."),
        "10.1038/s41467-023-41668-x": ("https://pmc.ncbi.nlm.nih.gov/articles/PMC10517128/", "OPEN_ACCESS_PAGE", "Use the open-access PMC copy instead of the blocked Nature PDF."),
    },
    "IN_BWH_HOT_DESERT": {
        "10.1016/j.crsus.2025.100364": ("https://repository.iitgn.ac.in/handle/IITG2025/28130", "REPOSITORY_PAGE", "Use the IIT Gandhinagar repository record."),
        "10.1016/j.landusepol.2015.11.001": ("https://www.sciencedirect.com/science/article/pii/S0264837715003440", "ARTICLE_PAGE", "Use the ScienceDirect article page."),
        "10.3390/su13073602": ("https://www.mdpi.com/2071-1050/13/7/3602", "ARTICLE_PAGE", "Use the MDPI article page instead of the PDF endpoint."),
        "10.1080/15481603.2025.2483458": ("https://www.tandfonline.com/doi/full/10.1080/15481603.2025.2483458", "ARTICLE_PAGE", "Use the Taylor & Francis article page."),
        "10.1080/15324982.2022.2045523": ("https://doi.org/10.1080/15324982.2022.2045523", "DOI_PAGE", "Use the DOI landing page."),
        "10.1002/asl.658": ("https://doi.org/10.1002/asl.658", "DOI_PAGE", "Use the DOI landing page."),
        "10.1029/2020JD032998": ("https://doi.org/10.1029/2020JD032998", "DOI_PAGE", "Use the DOI landing page."),
        "10.59194/MJEE2527111k": ("https://doi.org/10.59194/MJEE2527111k", "DOI_PAGE", "Use the DOI landing page."),
    },
}


def main() -> None:
    for region, mapping in LINKS.items():
        folder = ROOT / region
        source = folder / "research_papers.csv"
        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        for row in rows:
            doi = (row.get("doi") or "").strip()
            title = (row.get("title") or "").lower()
            if doi in mapping:
                link, link_type, note = mapping[doi]
            elif "Study of Land Use/Land Covers".lower() in title:
                link, link_type, note = ("https://epubs.icar.org.in/index.php/AAZ/article/view/62844", "ARTICLE_PAGE", "Use the ICAR article page; PDF download is available there.")
            elif "Quantifying the Spatio-temporal Dynamics".lower() in title:
                link, link_type, note = ("https://www.jetir.org/view?paper=JETIR1906A71", "ARTICLE_PAGE", "Use the JETIR article page; PDF download is available there.")
            elif "Impact of Grazing".lower() in title:
                link, link_type, note = ("https://www.nies.go.jp/50th/archive/houkoku/pdf/f091-1996.pdf", "PDF", "Direct PDF; may require manual retry if the host is slow.")
            else:
                link, link_type, note = (row.get("landing_url", ""), "LANDING_PAGE", "Use the landing page manually.")
            row["primary_link"] = link
            row["primary_link_type"] = link_type
            row["link_note"] = note

        fields = list(rows[0])
        with source.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        print(f"{region}: repaired {len(rows)} primary links")


if __name__ == "__main__":
    main()
