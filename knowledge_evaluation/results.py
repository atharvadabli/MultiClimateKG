"""Summarize live runs without publishing source passages, prompts or local paths."""
import json
from .graphs import ROOT,LOCAL
from .references import references,coverage
from .review import table


def trace(report, key):
    position = next((i for i,row in enumerate(report["claim_candidates"],1)
                     if row["claim_id"] == key), None)
    paths = [i for i,p in enumerate(report["paths"],1) if key in p["claim_ids"]]
    packed = any(key in p["claim_ids"] for p in report["synthesis_package"]["paths"])
    blocks = bool(report["source_blocks"].get(key))
    cited = any(key in item["support_claim_ids"] for item in report["synthesis"].get("items",[]))
    return [position,paths,packed,blocks,cited]


def publish():
    rows = []
    traces = []
    for file in sorted((LOCAL/"runs").glob("*/*/*/query_report.json")):
        region,group,qid,_ = file.relative_to(LOCAL/"runs").parts
        report = json.loads(file.read_text(encoding="utf8"))
        req = references(region)[qid]
        for number,alternatives in enumerate(req,1):
            for key in alternatives:
                traces.append([region,group,qid,number,key,*trace(report,key)])
        ranked = {r["claim_id"] for r in report["claim_candidates"]}
        cited = {key for item in report["synthesis"].get("items",[])
                 for key in item["support_claim_ids"]}
        folder = ROOT/region/group/"answers"
        folder.mkdir(exist_ok=True)
        path = folder/(qid+".md")
        text = f"# {qid.replace('_',' ').capitalize()}\n\nGenerated answer, pending scientific verification.\n\n"
        text += report["answer"].strip()+"\n\n## Pipeline warnings\n\n"
        text += "\n".join("- "+w for w in report["warnings"]) or "None"
        path.write_text(text+"\n",encoding="utf8")
        rows.append([region,group,qid,len(ranked),len(report["paths"]),coverage(req,ranked),
                     coverage(req,cited)," ".join(sorted(cited)),path.relative_to(ROOT).as_posix()])
    table(ROOT/"live_runs.csv",["region","graph","id","ranked_count","paths","reference_in_candidates",
           "reference_in_synthesis","synthesis_claims","answer_file"],rows)
    table(ROOT/"claim_trace.csv",["region","graph","id","requirement","claim","rank",
          "returned_path_positions","in_synthesis_paths","has_selected_passages","in_synthesis_items"],traces)
    print(len(rows),"live reports summarized")


if __name__=="__main__":
    publish()
