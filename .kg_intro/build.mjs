import {Presentation,PresentationFile} from '@oai/artifact-tool'
import fs from 'node:fs'
import {makeSpeakerNotesParagraphs,finalizePresentation} from 'file:///C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/artifact_tool_utils.mjs'
import {defineLayoutSlot,fillLayoutSlot} from 'file:///C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/native_layout_slots.mjs'
const p=Presentation.create({slideSize:{width:1280,height:720}}),ink='#102E3C',teal='#006A61',fontPolicy={basis:'design',families:['Arial']},root='climatekg/runtime/india_koppen/graphs/',src=root+'IN_BSH_SEMI_ARID/data/P000001/final/final_paper.json'
let s=p.slides.add()
function txt(str,left,top,width,height,size,bold=false,color=ink,name='Text'){
let a=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line:{style:'solid',width:0,fill:'none'}})
a.text=str;a.text.style={typeface:'Arial',fontSize:size,bold,color,insets:{left:0,right:0,top:0,bottom:0},autoFit:'none'}}
function notes(cues,...sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources})}
let l=p.layouts.add('Graph guide');l.setParentLayoutId(p.masters.add('ClimateKG').id)
let slot=defineLayoutSlot(l,{type:'title',index:0,name:'Title',position:{left:52,top:30,width:1180,height:60},style:{fontSize:44,typeface:'Arial',bold:true,color:ink,insets:{left:0,top:0,right:0,bottom:0}}})
function page(title,sub){s=p.slides.add({layoutId:l.id});s.background.fill='#FFFFFF';fillLayoutSlot(s,slot,title);txt(sub.replace(/\.$/, ''),52,100,1180,65,24,false,teal,'Subtitle')}
function shot(n,x,y,w){s.images.add({blob:fs.readFileSync('.kg_intro/'+n+'.png'),contentType:'image/png',alt:'Excerpt from '+src,position:{left:x,top:y,width:w,height:w*(40+n*26)/700}})}
function table(label,rows,h,sz){
let values=[[label,'What it means','BSh','Cwa','Total'],...rows.map(([a,b,x,y])=>[a,b,...[x,y,x+y].map(z=>z.toLocaleString('en-US'))])]
let t=s.tables.add({rows:values.length,columns:5,left:52,top:158,width:1176,height:h*values.length,columnWidths:[245,589,110,110,122],values})
t.borders.assign({style:'solid',width:1,fill:'#FFFFFF'})
values.forEach((r,i)=>{t.rows[i].height=h;r.forEach((v,j)=>{let c=t.getCell(i,j);c.fill=!i?ink:i===rows.length?'#D5EEE7':i%2?'#EDF4F6':'#F8FAFB';c.margins={left:10,right:10,top:2,bottom:2};c.anchor='center';c.text.style={typeface:'Arial',fontSize:sz,bold:!i||!j||j===4||i===rows.length,alignment:j>1?'right':'left',color:!i?'#FFFFFF':j===4?teal:ink}})})}
s.background.fill=ink
txt('ClimateKG',65,142,1120,116,96,true,'#89E4C7','Title')
txt('How a knowledge graph connects land use\nto climate research',68,278,1150,155,52,true,'#FFFFFF','Subtitle')
txt('Two regional graphs contain 5,404 nodes and 7,983 links.',70,514,1150,65,32,false,'#C7E8EF')
notes(['A node holds one item. A link explains how two items relate. Ask how we can trace a finding about irrigation back to the paper.'],root+'IN_BSH_SEMI_ARID/parquet_graph/manifest.json',root+'IN_CWA_HUMID_SUBTROPICAL/parquet_graph/manifest.json')
page('What do the seven types of nodes store?','Each node holds one item. BSh covers hot semi-arid areas. Cwa covers humid subtropical areas.')
table('Node type',[['Paper','A research paper',12,12],['SourceBlock','A passage from the paper',1915,1784],['Context','The conditions in a study',83,91],['Facet','One detail, such as the season',301,341],['Transition','A change from one setting to another',30,36],['Claim','A finding that links two States',157,168],['State','A concept and its condition or change',240,234],['All nodes','All seven types together',2738,2666]],49,24)
txt('A paper can appear in both graphs. The 325 Claims include 272 about causes and 53 about associations.',52,633,1176,60,24)
notes(['SourceBlocks account for about 68% of all nodes. They preserve the passages readers can check.','BSh has 123 causal and 34 associative Claims. Cwa has 149 causal and 19 associative Claims. An association alone cannot show what caused a change.'],root+'Both regional parquet_graph/manifest.json files','climatekg/runtime/evaluation/region_kg_metrics/region_kg_metrics.csv')
page('How do the 11 types of links connect nodes?','Each link, also called an edge, has a label. IN_PAPER identifies the paper that contains a passage.')
table('Link label',[['IN_PAPER','A passage belongs to a Paper.',1915,1784],['HAS_CONTEXT','A Paper describes a Context.',83,91],['PARENT_OF','A broader Context includes a narrower one.',71,79],['HAS_FACET','A Context has a specific detail.',301,341],['HAS_TRANSITION','A Paper describes a change.',30,36],['HAS_CLAIM','A Paper reports a finding.',157,168],['FROM','A Claim or Transition points to its start.',187,204],['TO','A Claim or Transition points to its result.',187,204],['SCOPED_TO','A Claim applies to a Context or Transition.',157,168],['CONDITIONED_BY','A Facet affects when a Claim applies.',20,55],['SUPPORTED_BY','An item links to a passage as evidence.',825,920],['All links','Includes the 1,745 evidence links',3933,4050]],40,20)
notes(['Both FROM and TO start at the Claim or Transition. A Claim links to States. A Transition links to Contexts.','Every node has at least one link. BSh has seven separate groups of connected nodes and Cwa has four. The average node has 2.87 links in BSh and 3.04 in Cwa.'],root+'Both regional parquet_graph/relationships.parquet tables, grouped by relationship_type','climatekg/parquet_graph.py, _relationships','climatekg/runtime/evaluation/region_kg_metrics/region_kg_metrics.csv')
page('How does a Claim connect two States?','The authors linked canal irrigation to an increase in land with crops or other vegetation.')
shot(15,52,180,700)
txt('The saved Claim',789,181,438,45,30,true)
txt('The “from” State records the start of canal irrigation. The “to” State records the increase in land area.',789,238,437,160,26)
txt('What does “causal” mean?',789,410,447,45,28,true)
txt('The authors saw irrigation as a cause of the change. Other Claims may simply report that two things changed together.',789,465,438,190,24)
txt('BSh paper P000001, excerpt from final_paper.json',52,635,720,45,22,false,teal)
notes(['The scope ID points to Transition P000001_T001. The paper describes changes between 1972–73 and 2006–07.','ClimateKG labels 272 Claims as causal and 53 as associations. It checks that conditions match before joining Claims through shared States.'],src+' under claims, P000001_CL001')
page('What does a State node contain?','BSh has 156 concepts across 240 States. Cwa has 159 concepts across 234 States.')
shot(7,52,177,700);shot(4,52,484,700)
txt('The result State',792,179,430,44,30,true)
txt('The concept is land area with crops or other vegetation. Its state is “increase”. Together they form one State node.',792,234,432,170,24)
txt('Evidence for this Claim',52,434,690,42,28,true)
txt('The two IDs point to passages in the same paper. Search for either ID in blocks.jsonl to read the text.',792,486,435,160,24)
txt('Both excerpts come from the same final_paper.json file.',52,647,1160,48,22,false,teal)
notes(['The graph stores concept and state as fields. Different conditions can give the same concept several State nodes. BSh has 156 distinct concept names across 240 States. Cwa has 159 across 234 States.','Aliases hold alternative names. The concept embedding is a list of numbers for finding similar terms. The screenshot stops before those numbers.','The two passages support the Claim. Every saved Claim has an evidence link, which lets a reader check its accuracy.'],src+' under states and claims',root+'Both regional parquet_graph/states.parquet tables, distinct concept values','climatekg/models.py, State')
page('Where can I find the original files?','Start in climatekg/runtime/india_koppen/graphs/ and choose a region.')
txt('BSh uses IN_BSH_SEMI_ARID.   Cwa uses IN_CWA_HUMID_SUBTROPICAL.',52,163,1190,48,26,true)
for(let [y,a,b] of [[245,'data/P000001/final/final_paper.json','Open this text file for the saved Claims and States. The screenshots use the BSh folder.'],[350,'data/P000001/blocks/blocks.jsonl','Look up the evidence IDs here. Open data/P000001/source/paper.pdf for the original paper.'],[455,'parquet_graph/','This folder holds seven node tables, including states.parquet and claims.parquet. The file relationships.parquet lists the links.'],[588,'parquet_graph/ann/','These search files help ClimateKG find similar Contexts, Claims, States and Transitions.']]){
txt(a,52,y,1176,40,26,true,teal);txt(b,52,y+40,1176,65,24)}
notes(['Each row in evidence_links.parquet records a link to evidence. The relationship totals already include these links. The file manifest.json gives table counts.','The seven node files are papers.parquet, source_blocks.parquet, contexts.parquet, facets.parquet, transitions.parquet, claims.parquet and states.parquet.','For a different paper, replace P000001 with its ID. In a query, ClimateKG checks the setting before it connects findings and cites the supporting passages.'],root,src,'climatekg/parquet_graph.py')
for(let [i,slide] of p.slides.items.entries())fs.writeFileSync('.kg_intro/s'+i+'.png',new Uint8Array(await(await p.export({slide,format:'png',scale:1})).arrayBuffer()))
let workspaceDir=process.cwd(),candidatePath=workspaceDir+'/.kg_intro/draft.pptx',d='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/'
await(await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({workspaceDir,candidatePath,finalPath:workspaceDir+'/ppt_outputs/ClimateKG_guide.pptx',pythonExecutable:'C:/Users/DELL/AppData/Local/Programs/Python/Python313/python.exe',integrityValidatorPath:d+'inspect_presentation_package_integrity.py',layoutValidatorPath:d+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','2','--require-native-table-slide','3'],requiredNativeTableOwnerSlides:[2,3],fontPolicy,verifyArtifactToolImport:true,receiptPath:workspaceDir+'/.kg_intro/report.json'})

