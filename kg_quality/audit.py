"""Read-only regional graph audit. Run with Python 3.11+ and PyArrow."""
import argparse
import csv
import hashlib
import json
import re
import fitz
from collections import Counter, defaultdict
from pathlib import Path
import sys

import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from climatekg.canonicalize import state_id


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def ratio(n, d):
    return dict(count=n, denominator=d, percent=round(100*n/d, 2) if d else None)


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf8")


def clean(s):
    return " ".join(s.casefold().split())


def audit(folder, out, reviews, dates, as_of, window):
    root = folder / "parquet_graph"
    region = folder.name
    out.mkdir(parents=True, exist_ok=True)

    def read(name):
        file = root / (name + ".parquet")
        columns = [k for k in pq.read_schema(file).names if "embedding" not in k]
        return pq.read_table(file, columns=columns).to_pylist()

    def index(name):
        rows = read(name)
        result = {x["id"]: x for x in rows}
        if name == "states":
            for row in rows:
                if any(row[k] != result[row["id"]][k] for k in ("concept","state")):
                    raise ValueError(f"State collision {row}")
        elif len(rows) != len(result):
            raise ValueError(f"{region}: repeated ID in {name}")
        return result

    papers, blocks, contexts, facets, transitions, states, claims = map(
        index, ["papers","source_blocks","contexts","facets","transitions","states","claims"])
    edges = defaultdict(list)
    for e in read("relationships"):
        edges[e["source_id"], e["relationship_type"]].append(e["target_id"])
    evidence = defaultdict(list)
    for e in read("evidence_links"):
        evidence[e["object_id"]].append(e["source_block_id"])

    def owned(table, key, paper):
        return key in table and table[key]["owner_paper_id"] == paper

    attached = {f["context_id"] for f in facets.values()
                if owned(contexts, f["context_id"], f["owner_paper_id"])}
    missing = sorted(set(contexts) - attached)
    groups = defaultdict(list)
    issues, queue, verdicts = {}, [], Counter()
    for cid, c in claims.items():
        pid = c["paper_id"]
        refs = c["evidence_block_ids"] or []
        errors = []
        if not refs or any(not owned(blocks, b, pid) or not blocks[b]["text"].strip() for b in refs):
            errors.append("missing, empty or foreign passage")
        if sorted(refs) != sorted(evidence[cid]) or sorted(refs) != sorted(edges[cid,"SUPPORTED_BY"]):
            errors.append("evidence tables disagree")
        if pid not in papers or cid not in edges[pid,"HAS_CLAIM"] or c["owner_paper_id"] != pid:
            errors.append("paper ownership")
        scope = c["scope_id"]
        table = {"context": contexts, "transition": transitions}.get(c["scope_type"], {})
        if not owned(table, scope, pid) or edges[cid,"SCOPED_TO"] != [scope]:
            errors.append("invalid scope")
        elif table is transitions:
            for side in ("from","to"):
                key = table[scope][side+"_context_id"]
                if not owned(contexts,key,pid) or edges[scope,side.upper()] != [key]:
                    errors.append("transition "+side)
        for side in ("from","to"):
            endpoint = json.loads(c[side+"_json"])
            key = state_id(endpoint["concept"], endpoint["state"])
            if (key not in states or edges[cid,side.upper()] != [key] or
                any(states[key][field] != endpoint[field] for field in ["concept","state"])):
                errors.append("invalid "+side+" State")
        cond = c["conditioning_facet_ids"] or []
        if sorted(cond) != sorted(edges[cid,"CONDITIONED_BY"]) or any(not owned(facets,k,pid) for k in cond):
            errors.append("conditioning facets")
        if errors:
            issues[cid] = errors
        passages = {b: blocks.get(b,{}).get("text") for b in refs}
        record = dict(region=region, claim=c, passages=passages, scope=table.get(scope),
                      conditions=[facets.get(k) for k in cond])
        fingerprint = digest(record)
        vote = reviews.get((region,cid))
        status = "pending"
        if vote:
            status = vote["decision"] if vote["fingerprint"] == fingerprint else "stale"
            if status not in ("supported","partial","unsupported","unclear","stale"):
                raise ValueError(status)
        verdicts[status] += 1
        queue.append(dict(**record, fingerprint=fingerprint, status=status, errors=errors))
        signature = (pid,scope,c["from_json"],c["to_json"],c["relation"],c["evidence_role"],
                     tuple(sorted(cond)),tuple(sorted(refs)),clean(c["description"]))
        groups[signature].append(cid)

    years, identities, conflicts = [], defaultdict(list), []
    for pid, item in papers.items():
        pdf = folder/"data"/pid/"source"/"paper.pdf"
        doi = None
        if pdf.exists():
            with fitz.open(pdf) as doc:
                identifiers = re.findall(r'10\.\d{4,9}/[\w.\-()]+', doc[0].get_text())
                doi = next((k.lower().rstrip(".") for k in identifiers
                            if not k.lower().rstrip(".").endswith(".s1")), None)
            sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
            identities[sha].append(pid)
        else:
            sha = None
        year = item["year"]
        reference = dates.get(region,{}).get(pid)
        if reference and year != reference["year"]:
            conflicts.append(pid)
        years.append(dict(id=pid,title=item["title"],doi_candidate=doi,stored=year,checked=reference,sha256=sha))
    recent = [y["id"] for y in years if y["id"] not in conflicts and y["stored"]
              and as_of-window < int(y["stored"]) <= as_of]
    duplicates = [g for g in groups.values() if len(g)>1]
    write(out/"claim_review.json", queue)
    write(out/"diagnostics.json", dict(issues=issues,contexts_without_facets=missing,
          paper_dates=years,year_conflicts=conflicts,recent_record_ids=recent,
          repeated_claims=duplicates, repeated_pdfs=[g for g in identities.values() if len(g)>1]))
    judged = sum(verdicts[k] for k in ("supported","partial","unsupported"))
    return dict(unique_states=len(states),doi_candidates={x["id"]:x["doi_candidate"] for x in years},claims=len(claims),papers=len(papers),
        accuracy=dict(review_status=dict(verdicts),pilot_support=ratio(verdicts["supported"],judged),
                      resolvable=ratio(sum("missing, empty or foreign passage" not in r["errors"] for r in queue),len(queue))),
        consistency=ratio(len(claims)-len(issues),len(claims)),
        completeness=ratio(len(contexts)-len(missing),len(contexts)),
        timeliness=dict(recent_stored_year_screen=ratio(len(recent),len(papers)),
                        spot_checked_conflicts=conflicts,latest_literature_coverage=None),
        redundancy=ratio(sum(len(g)-1 for g in duplicates),len(claims)),
        pdf_hashes=dict(identities))


def run():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path,default=HERE.parent/"climatekg/runtime/india_koppen")
    p.add_argument("--out",type=Path,default=HERE/"results")
    p.add_argument("--reviews",type=Path,default=HERE/"reviews.csv")
    p.add_argument("--as-of",type=int,default=2026)
    p.add_argument("--window",type=int,default=5)
    args=p.parse_args()
    if args.window < 1:
        p.error("window must be positive")
    votes={}
    if args.reviews.exists():
        with args.reviews.open(encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                key=row["region"],row["id"]
                if key in votes or not row["reason"].strip():
                    raise ValueError(key)
                votes[key]=row
    dates=json.loads((HERE/"dates.json").read_text())
    names=sorted({d.name for base in ("regions","graphs") for d in (args.root/base).glob("IN_*") if d.is_dir()})
    if not names:
        p.error("no regional folders found")
    result=dict(as_of=args.as_of,window=args.window,regions={})
    hashes=defaultdict(list)
    dois=defaultdict(list)
    args.out.mkdir(parents=True,exist_ok=True)
    for name in names:
        folder=args.root/"graphs"/name
        if not (folder/"parquet_graph").is_dir():
            result["regions"][name]={"status":"no graph"}
            continue
        r=audit(folder,args.out/name,votes,dates,args.as_of,args.window)
        for pid, doi in r.pop("doi_candidates").items():
            if doi:
                dois[doi].append(name+"/"+pid)
        for sha, ids in r.pop("pdf_hashes").items():
            hashes[sha].extend([name+"/"+i for i in ids])
        result["regions"][name]=r
    result["possible_shared_studies"]={k:v for k,v in dois.items() if len(v)>1}
    result["unique_pdf_files"]=len(hashes)
    result["shared_files"]={k:v for k,v in hashes.items() if len({i.split("/")[0] for i in v})>1}
    write(args.out/"summary.json",result)


if __name__=="__main__":
    run()

