"""Summarize live runs without publishing source passages, prompts or local paths."""
import json
from .graphs import ROOT,LOCAL
from .references import references,coverage
from .review import table


def publish():
    rows = []
    for file in sorted((LOCAL/"runs").glob("*/*/*/query_report.json")):
        region,group,qid,_ = file.relative_to(LOCAL/"runs").parts
        report = json.loads(file.read_text(encoding="utf8"))
        req = references(region)[qid]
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
    print(len(rows),"live reports summarized")


if __name__=="__main__":
    publish()
