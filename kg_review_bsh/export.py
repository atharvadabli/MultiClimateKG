from pathlib import Path
import pyarrow.parquet as pq,json,collections,hashlib,csv
out=Path('kg_review_bsh')
def save(name,obj):
 (out/name).write_text(json.dumps(obj,ensure_ascii=False,default=str),encoding='utf8')
types=dict(Paper='papers',SourceBlock='source_blocks',Context='contexts',Facet='facets',Transition='transitions',Claim='claims',State='states')
profiles=[]
for region in ['BSH','CWA']:
 d=next(Path('climatekg/runtime/india_koppen/regions').glob('IN_'+region+'*/graph/parquet_graph'))
 def read(t):
  f=pq.ParquetFile(d/(t+'.parquet'))
  return f.read(columns=[c for c in f.schema_arrow.names if 'embedding' not in c and c not in ['source_file','metadata_json','_row_order']]).to_pylist()
 nodes={k:read(v) for k,v in types.items()}
 edges=read('relationships')
 for p in nodes['Paper']:
  pid=p['id']
  blocks=[b['text'] for b in nodes['SourceBlock'] if b['paper_id']==pid]
  profiles.append([region,pid,p['title'],p['doi'],hashlib.sha256(''.join(blocks).encode()).hexdigest(),sum(c['paper_id']==pid for c in nodes['Claim'])])
 if region!='BSH':continue
 ids={n['id']:k for k,rows in nodes.items() for n in rows}
 allowed={line.split("#")[0].strip().replace(')-[:',' ').replace(']->(',' ').strip('()') for line in Path('land_atmosphere_kg_indexing_pipeline.md').read_text(encoding='utf8').split('## Relationships\n')[1].split(' ```'.strip())[1].splitlines() if line.startswith('(')}
 errors=[]
 count=collections.Counter()
 for e in edges:
  s,r,t=e['source_id'],e['relationship_type'],e['target_id']
  count[s,r]+=1
  if f'{ids.get(s)} {r} {ids.get(t)}' not in allowed:errors.append(e)
 for i,k in ids.items():
  if k in ['Claim','Transition']:
   for r in ['FROM','TO']+(['SCOPED_TO'] if k=='Claim' else []):
    if count[i,r]!=1:errors.append([i,r,count[i,r]])
   if not count[i,'SUPPORTED_BY']:errors.append([i,'missing evidence'])
 repeats={i:[n['owner_paper_id'] for n in nodes['State'] if n['id']==i] for i,v in collections.Counter(n['id'] for n in nodes['State']).items() if v>1}
 print(len(ids),len(edges),len(errors),errors[:1],repeats)
 save('checks.json',dict(distinct_ids=len(ids),edges=len(edges),endpoint_and_claim_transition_errors=errors,repeated_states=repeats))
 save('BSH.json',dict(nodes=nodes,edges=edges))
 sample=[e for e in edges if e['paper_id']=='P000003']
 keep={e[c] for e in sample for c in ['source_id','target_id']}
 assert sample and keep<=ids.keys()
 save('P000003.json',dict(nodes={k:[n for n in rows if n['id'] in keep and n.get('owner_paper_id','P000003')=='P000003'] for k,rows in nodes.items()},edges=sample))
with (out/'regional_inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['region','local_id','extracted_title','extracted_doi','block_text_sha256','claims'])
 w.writerows(profiles)
