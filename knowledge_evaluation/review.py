"""Build the reviewer-facing inventories without publishing article passages."""
from collections import Counter
from statistics import mean
import csv
import json
import pyarrow.parquet as pq
from .graphs import ROOT, LOCAL, GROUPS, SURFACE, ATMOSPHERE, RETAINED, groups, papers
from .references import baseline, references, coverage

TOPICS = {
    "BSH": [
        "Indira Gandhi Canal and vegetation expansion", "Deccan tower measurements of surface exchange",
        "Krishna water balance and seasonal station temperature", "Land cover effects on temperature and rain",
        "Rainfed and irrigated land conversion and atmospheric response",
        "Agricultural conversion and seasonal moisture flux", "Irrigated basin water balance and land surface cooling",
        "Regional air temperature contrasts under land cover change", "Irrigation and monsoon circulation",
        "Paddy management and monsoon rainfall shifts", "Seasonal cropland greening",
        "Rajasthan vegetation and hydroclimate"],
    "CWA": [
        "Green Revolution and growing season air temperature", "Census irrigation and premonsoon heat stress",
        "Irrigation and moist heat extremes", "Antecedent soil moisture and monsoon onset",
        "Rainfed and irrigated surface energy exchange", "Agricultural conversion and moisture flux",
        "Basin water balance and land surface cooling", "Irrigation and monsoon circulation",
        "Paddy management and monsoon rainfall shifts", "River interlinking and rainfall redistribution",
        "Wetland conversion and surface heat flux", "Eastern India surface temperature trends"]
}
WHY = {
    SURFACE: "Read for changes in land, vegetation, water or surface heat exchange. Some papers also measure atmospheric outcomes.",
    ATMOSPHERE: "Read for air temperature, heat stress, winds or rainfall. Surface drivers can appear in these papers too.",
    "shared_publications": "The five studies represented in both inventories. Regional IDs and extracted claims can differ.",
    "region_exclusive": "Publications present only in this regional inventory. Membership alone does not establish climate specificity.",
    "all_papers": "Regional reference graph with all twelve papers.",
    RETAINED: "Nine retained studies for a blind audit. Keep the other folders and reference answers hidden from the reviewer.",
    "withheld_station_basin_and_monsoon_studies": "Held out to test winter station trends, basin land surface temperature and the 925 hPa wind anomaly. Other studies still cover irrigation."
}


def table(path, header, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def audit(folder, expected):
    allowed = set()
    spec = (ROOT.parent / "land_atmosphere_kg_indexing_pipeline.md").read_text(encoding="utf8")
    for line in spec.split("## Relationships\n")[1].split(chr(96)*3)[1].splitlines():
        if line.startswith("("):
            allowed.add(line.split("#")[0].strip().replace(")-[:"," ").replace("]->("," ").strip("()"))
    kinds = {}
    for kind,filename in zip("Paper SourceBlock Context Facet Transition Claim State".split(),
                             "papers source_blocks contexts facets transitions claims states".split()):
        for key in pq.read_table(folder / (filename+".parquet"),columns=["id"])["id"].to_pylist():
            if key in kinds and (kind != "State" or kinds[key] != kind):
                raise ValueError(key)
            kinds[key] = kind
    edges = pq.read_table(folder / "relationships.parquet").to_pylist()
    counts = Counter()
    for edge in edges:
        s,r,t = edge["source_id"],edge["relationship_type"],edge["target_id"]
        if edge["paper_id"] not in expected or f"{kinds[s]} {r} {kinds[t]}" not in allowed:
            raise ValueError(edge)
        counts[s,r] += 1
    for key,kind in kinds.items():
        if kind in ("Claim","Transition"):
            for rel in ["FROM","TO"] + (["SCOPED_TO"] if kind=="Claim" else []):
                if counts[key,rel] != 1:
                    raise ValueError((key,rel))
            if not counts[key,"SUPPORTED_BY"]:
                raise ValueError(key)
    return [len(kinds),len(edges),len(set(kinds.values())),len(set(e["relationship_type"] for e in edges))]


def review(region):
    corpus = papers(region)
    base = ROOT / region
    plan = groups(region)
    refs = references(region)
    with (base / "questions.csv").open() as f:
        questions = {v["id"]:v["question"] for v in csv.DictReader(f)}
    claims = {}
    inventory = []
    for i,p in corpus.items():
        pages = {b.id:b.page for b in p.source_blocks}
        for c in p.claims:
            d = c.model_dump(by_alias=True)
            if not c.evidence_block_ids:
                raise ValueError(c.id)
            claims[c.id] = [c.id, c.paper_id, c.scope_type,c.scope_id,
                            d["from"]["concept"],d["from"]["state"],d["relation"],
                            d["to"]["concept"],d["to"]["state"],c.description,
                            " ".join(c.conditioning_facet_ids),
                            " | ".join(f"{b} p.{pages[b]}" for b in c.evidence_block_ids)]
        inventory.append([p.paper.id,TOPICS[region][i-1],p.paper.title,p.paper.doi,
                          len(p.claims),len(p.contexts),len(p.facets),len(p.transitions),len(p.source_blocks)])
    assert set(refs)==set(questions)
    assert all(key in claims for req in refs.values() for alt in req for key in alt)
    table(base/"scientific_relationships.csv",
          ["claim","paper","scope","scope_id","source","condition","relation","target","outcome","finding","facets","source_blocks_and_pages"],claims.values())
    audit_rows = []
    selected = {}
    for name,nums in plan.items():
        folder = base / name
        folder.mkdir(exist_ok=True)
        records = [inventory[i-1] for i in nums]
        table(folder/"papers.csv",["paper","study_focus","extracted_title","doi","claims","contexts","facets","transitions","passages"],records)
        ids = {r[0] for r in records}
        actual = LOCAL / region / name
        selected[name] = set(pq.read_table(actual/"claims.parquet",columns=["id"])["id"].to_pylist())
        assert selected[name] == {k for k,v in claims.items() if v[1] in ids}
        audit_rows.append([name,len(nums),len(selected[name]),*audit(actual,ids)])
        intro = [f"# {name.replace('_',' ').capitalize()} ({region})","",WHY[name],"",
                 f"{len(records)} papers and {len(selected[name])} claims. [Inventory](papers.csv) · [Question coverage](../coverage.csv) · [Evidence IDs](../scientific_relationships.csv)",""]
        intro.extend(f"- {r[0]} — {r[1]} ({r[4]} claims)" for r in records)
        (folder/"README.md").write_text("\n".join(intro)+"\n",encoding="utf8")
    table(base/"structure.csv",["graph","papers","claims","distinct_node_ids","edges","node_types","edge_types"], audit_rows)
    table(base/"coverage.csv",["id","question","requirements (AND between groups, OR within)",*plan],
          [[k,q,json.dumps(refs[k]),*[coverage(refs[k],selected[n]) for n in plan]] for k,q in questions.items()])
    rows = baseline(region,corpus)
    table(base/"equal_size_baselines.csv",["operation","selected_or_added","full_anchor_sets","complement_full_anchor_sets"],rows)
    print(region,len(claims),mean(row[2] for row in rows if row[0]=="partition"))
    for n in plan:
        print(n,Counter(coverage(r,selected[n]) for r in refs.values()))
    print(rows[-8:] if region=="BSH" else "")


if __name__ == "__main__":
    for region in GROUPS:
        review(region)
