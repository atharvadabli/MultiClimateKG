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
s.background.fill='#FFFFFF'
txt('ClimateKG terms in one irrigation study',42,18,1200,56,42,true,ink,'Title')
txt('How do the concept and the state fit together in one State node?',44,73,1200,35,24,false,teal,'Subtitle')
let values=[
['Term','What it means','Example from Rajasthan, India'],
['Concept','What are we looking at?','The area of land with crops or other plants'],
['state','How did it change?','It increased.'],
['State node','A concept and its state together','More land had crops or other plants.'],
['Node','One item in the graph','The study itself is a Paper node.'],
['Relationship','A link between two nodes','HAS_CLAIM links the paper to its finding.'],
['Context','The setting for a finding','Rajasthan before canal irrigation expanded'],
['Facet','One specific detail about that setting','Much of the land was desert or semi-arid.'],
['Transition','A change between two settings','Land cover before and after canal expansion'],
['Claim','A finding that links two States','The authors linked irrigation to more plant cover.'],
['SourceBlock','A passage that supports a finding','Supporting passage P000001:S14:P0054'],
['Paper','The original study behind the finding','Study P000001 on the Indira Gandhi Canal'],
['Mechanism path','Linked Claims that explain a change','One step links irrigation to more plant cover.']
]
let t=s.tables.add({rows:values.length,columns:3,left:42,top:116,width:1196,height:546,columnWidths:[207,438,551],values})
t.borders.assign({style:'solid',width:1,fill:'#FFFFFF'})
values.forEach((r,i)=>{t.rows[i].height=42;r.forEach((v,j)=>{let c=t.getCell(i,j);c.fill=!i?ink:i<4?'#D5EEE7':i%2?'#EDF4F6':'#F8FAFB';c.margins={left:11,right:7,top:2,bottom:2};c.anchor='center';c.text.style={typeface:'Arial',fontSize:20,bold:!i||!j,alignment:'left',color:!i?'#FFFFFF':i<4&&!j?teal:ink}})})
notes(['The lowercase state is a field. A State node holds that field together with its concept. The two fields are not separate nodes.','The study compares 1972–73 with 2006–07. The Claim records the authors’ interpretation. A longer path would need other findings under compatible conditions.'],src+' under P000001_CL001 and P000001_T001','climatekg/models.py and climatekg/parquet_graph.py')
fs.writeFileSync('.kg_intro/terms.png',new Uint8Array(await(await p.export({slide:s,format:'png',scale:1})).arrayBuffer()))
let workspaceDir=process.cwd(),candidatePath=workspaceDir+'/.kg_intro/terms.pptx',d='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/'
await(await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({requestedSlideCount:1,workspaceDir,candidatePath,finalPath:workspaceDir+'/ppt_outputs/ClimateKG_terms.pptx',pythonExecutable:'C:/Users/DELL/AppData/Local/Programs/Python/Python313/python.exe',integrityValidatorPath:d+'inspect_presentation_package_integrity.py',layoutValidatorPath:d+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','1'],requiredNativeTableOwnerSlides:[1],fontPolicy,verifyArtifactToolImport:true,receiptPath:workspaceDir+'/.kg_intro/terms-report.json'})


