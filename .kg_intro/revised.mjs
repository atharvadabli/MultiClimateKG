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
const file=root+'IN_CWA_HUMID_SUBTROPICAL/data/P000008/final/final_paper.json'
function start(title,subtitle,first=false){if(!first)s=p.slides.add();s.background.fill='#FFFFFF';txt(title,42,22,1200,57,40,true,'#20272D','Title');txt(subtitle,43,82,1196,38,22,false,'#43505A','Subtitle')}
function table(rows,widths,top,h,size=20){
let t=s.tables.add({rows:rows.length,columns:widths.length,left:42,top,width:1196,height:h*rows.length,columnWidths:widths,values:rows})
t.borders.assign({style:'solid',width:1,fill:'#FFFFFF'})
rows.forEach((r,i)=>{t.rows[i].height=r[0]===''?24:h;r.forEach((v,j)=>{let c=t.getCell(i,j);c.fill=r[0]===''?'#FFFFFF':i?'#F1F3F4':'#323C44';c.margins={left:10,right:10,top:1,bottom:1};c.anchor='center';c.text.style={typeface:'Arial',fontSize:size,bold:!i||!j,alignment:widths[j]<=120?'right':'left',color:i?'#20272D':'#FFFFFF'}})})}
function pic(n,x,y,w){s.images.add({blob:fs.readFileSync('.kg_intro/cwa'+n+'.png'),contentType:'image/png',alt:'Original JSON excerpt from '+file,position:{left:x,top:y,width:w,height:w*(40+30*n)/650}})}
function line(str,x,y,w,h,b=false,z=22){txt(str,x,y,w,h,z,b,'#242D34')}
start('The seven node types in ClimateKG','A node is a graph record with a type and an ID. (It represents one item, such as a paper or a finding.)',true)
table([['Node type','Definition (plain meaning)'],
['Paper','A publication record. (The study behind a finding.)'],
['SourceBlock','A passage with its own ID. (The text you can check.)'],
['Context','A set of study conditions. (Where and when a finding applies.)'],
['Facet','One property of a Context. (A detail such as the season.)'],
['Transition','A change between two Contexts. (How the starting and ending conditions differ.)'],
['Claim','A finding that links two States. (What the authors report under specific conditions.)'],
['State','A scientific condition that a Claim links to. (The starting point or result of a finding.)'],
['',''],
['Concept','The variable or process a State describes. (What the study tracks, such as air temperature.)'],
['state','The condition or change of a concept. (What happened to it, such as a decrease.)'],
['State node','A graph record that pairs a concept with its state. (Air temperature decreased.)']
],[210,986],132,47,22)
notes(['The last three rows explain the State node listed above. Concept and state are fields within that node.'],'climatekg/models.py, State','climatekg/canonicalize.py, state_id')
start('The 11 relationship types in ClimateKG','A relationship is a directed link between nodes. (Read each row from the starting node to the node it points to.)')
table([['Relationship','Starts at','Points to','Meaning','Links'],
['IN_PAPER','SourceBlock','Paper','Identifies the source paper.','3,699'],
['HAS_CONTEXT','Paper','Context','Describes the study setting.','174'],
['PARENT_OF','Context','Context','Links a setting to a more specific one.','150'],
['HAS_FACET','Context','Facet','Adds a detail about the setting.','642'],
['HAS_TRANSITION','Paper','Transition','Describes a change in setting.','66'],
['HAS_CLAIM','Paper','Claim','Reports a finding.','325'],
['FROM','Claim or Transition','State or Context','Identifies the starting point.','391'],
['TO','Claim or Transition','State or Context','Identifies the result or end point.','391'],
['SCOPED_TO','Claim','Context or Transition','Shows where the finding applies.','325'],
['CONDITIONED_BY','Claim','Facet','Identifies a condition that matters.','75'],
['SUPPORTED_BY','Scientific record','SourceBlock','Points to the supporting passage.','1,745']],[228,216,239,409,104],130,38,19.333333333333332)
line('The 7,983 links include 1,745 evidence links. FROM and TO connect a Claim to States and a Transition to Contexts.',43,665,1195,45,false,20)
notes(['The BSh graph contains 3,933 links and the Cwa graph contains 4,050. Each Claim points out to both its starting and resulting States. Evidence links also appear in their own table.'],root+'Both regional parquet_graph/relationships.parquet files, grouped by relationship_type','climatekg/parquet_graph.py, _relationships')
start('How a concept and a state form one State node','These screenshots show parts of the same JSON file. JSON stores information as named fields and their values')
line('State node',42,144,550,38,true,26);pic(5,42,195,570)
line('Concept',42,384,560,34,true);line('A scientific variable or process. (What the study tracks.) Evapotranspiration is water moving into the air from soil and plants.',42,418,553,110)
line('state',42,530,545,35,true);line('A condition or change. (What happened to the process.) Here it increased. The State node stores both fields under one ID.',42,564,550,129)
line('Claim',648,144,569,38,true,26);pic(13,648,195,590)
line('The authors report that higher evapotranspiration lowered air temperature two metres above the ground in the July conditions they studied.',648,605,590,110,false,20)
notes(['The ID identifies the concept and state together. Aliases store other names. The concept embedding holds numbers that help find similar concepts. The screenshot ends before those numbers.','The FROM and TO fields show the two States. The scope ID points to Context P000008_C004. ClimateKG classifies 272 Claims as causal and 53 as associations. An association alone does not show cause.'],file+' under states and claim P000008_CL008','climatekg/runtime/evaluation/region_kg_metrics/region_kg_metrics.csv')
start('How to trace a Claim back to the paper','Each evidence ID points to one passage. (It tells you which part of the paper to read.)')
pic(4,42,146,535)
line('The Claim cites two passages. Search for either ID in blocks.jsonl to read the text. Open paper.pdf to see it in the full study.',615,151,600,145)
line('Where ClimateKG stores the records',42,306,1190,39,true,26)
line('climatekg/runtime/india_koppen/graphs/IN_CWA_HUMID_SUBTROPICAL/',42,351,1190,34,false,20)
table([['File or folder within this graph','What you will find'],
['data/P000008/final/final_paper.json','The paper’s nodes, Claims and evidence IDs'],
['data/P000008/blocks/blocks.jsonl','The text of each passage, with its ID'],
['data/P000008/source/paper.pdf','The original paper'],
['parquet_graph/','Node tables, relationships.parquet and evidence_links.parquet'],
['parquet_graph/ann/','Search indexes for finding similar records']],[492,704],395,39)
line('A mechanism path links Claims through shared States. (It explains a change step by step.) ClimateKG checks that the study conditions fit before joining the findings.',42,645,1190,69,false,20)
notes(['The evidence IDs belong to P000008_CL008. Check both passages before using the authors’ interpretation.','Parquet stores tables. The seven node tables are papers, source_blocks, contexts, facets, transitions, claims and states. The FAISS indexes help find candidates. Similarity alone does not establish that a finding applies.'],file,'climatekg/parquet_graph.py','land_atmosphere_kg_query_pipeline.md')
for(let [i,slide] of p.slides.items.entries())fs.writeFileSync('.kg_intro/revised'+i+'.png',new Uint8Array(await(await p.export({slide,format:'png',scale:1})).arrayBuffer()))
let workspaceDir=process.cwd(),candidatePath=workspaceDir+'/.kg_intro/reference_v2.pptx',d='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/'
await(await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({workspaceDir,candidatePath,finalPath:workspaceDir+'/ppt_outputs/ClimateKG_reference_v2.pptx',pythonExecutable:'C:/Users/DELL/AppData/Local/Programs/Python/Python313/python.exe',integrityValidatorPath:d+'inspect_presentation_package_integrity.py',layoutValidatorPath:d+'inspect_presentation_layout_geometry.py',coverExhibitRequestQuote:'make one common table',layoutArgs:['--cover-role','explicit_hybrid','--allow-cover-table','--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','1','--require-native-table-slide','2','--require-native-table-slide','4'],requiredNativeTableOwnerSlides:[1,2,4],fontPolicy,verifyArtifactToolImport:true,receiptPath:workspaceDir+'/.kg_intro/reference_v2-report.json'})





