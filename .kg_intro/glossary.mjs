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
const groups=[
['ClimateKG nodes, relationships and States',[
['Node','A graph object with an ID and a type.\n(One item the graph stores.)','Paper P000001 represents the Rajasthan study.'],
['Relationship','A named, directed link between two nodes.\n(How one item connects to another.)','HAS_CLAIM links the paper to a finding it reports.'],
['Concept','The scientific variable or process in a State.\n(What the researchers studied.)','The area of land with crops or other vegetation'],
['state','The condition or change of a concept.\n(What happened to that variable.)','Increase'],
['State node','A node that pairs a concept with a state.\n(The variable and its condition in one record.)','The area of land with crops or other vegetation increased.'],
['Claim','A finding that links two States within a scope.\n(What the authors found under specific conditions.)','The authors linked canal irrigation to an increase in plant cover.']]],
['Study conditions, evidence and reasoning in ClimateKG',[
['Context','A set of conditions that defines a study setting.\n(Where and when a finding applies.)','Rajasthan in 1972–73, before canal irrigation expanded'],
['Facet','A property that describes one part of a Context.\n(One detail about the study setting.)','Much of the region was desert or semi-arid land.'],
['Transition','A directed change between two Contexts.\n(How the starting and ending settings differ.)','The study compares land cover in 1972–73 and 2006–07 as irrigation expanded.'],
['Paper','A node that identifies a research publication.\n(The study that reported the finding.)','Paper P000001 describes the Indira Gandhi Canal project.'],
['SourceBlock','A passage with a unique ID in a Paper.\n(The text you can check for evidence.)','Passage P000001:S14:P0054 supports the irrigation finding.'],
['Mechanism path','A sequence of Claims that share States and have compatible Contexts.\n(How findings fit together to explain a change.)','The link between irrigation and plant cover gives one step. More steps need further evidence.']]]]
for(let [k,[title,rows]] of groups.entries()){
if(k)s=p.slides.add()
s.background.fill='#FFFFFF'
txt(title,42,24,1200,58,40,true,ink,'Title')
let values=[['Term','Technical definition (plain meaning)','Example from Rajasthan, India'],...rows]
let t=s.tables.add({rows:7,columns:3,left:42,top:100,width:1196,height:580,columnWidths:[201,548,447],values})
t.borders.assign({style:'solid',width:1,fill:'#FFFFFF'})
values.forEach((r,i)=>{t.rows[i].height=i?88:52;r.forEach((v,j)=>{let c=t.getCell(i,j);c.fill=i?'#EFF5F6':ink;c.margins={left:11,right:8,top:2,bottom:2};c.anchor='center';c.text.style={typeface:'Arial',fontSize:20,bold:!i||!j,alignment:'left',color:i?ink:'#FFFFFF'}})})
notes([k?'The authors compared two periods. A longer mechanism path would require evidence for every additional step.':'The fields concept and state belong to one State node. A Claim connects a starting State and a resulting State.'],src+' under P000001_CL001 and P000001_T001','climatekg/models.py and climatekg/parquet_graph.py')
fs.writeFileSync('.kg_intro/glossary'+k+'.png',new Uint8Array(await(await p.export({slide:s,format:'png',scale:1})).arrayBuffer()))
}
let workspaceDir=process.cwd(),candidatePath=workspaceDir+'/.kg_intro/glossary.pptx',d='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/'
await(await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({requestedSlideCount:2,workspaceDir,candidatePath,finalPath:workspaceDir+'/ppt_outputs/ClimateKG_glossary.pptx',pythonExecutable:'C:/Users/DELL/AppData/Local/Programs/Python/Python313/python.exe',integrityValidatorPath:d+'inspect_presentation_package_integrity.py',layoutValidatorPath:d+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','1','--require-native-table-slide','2'],requiredNativeTableOwnerSlides:[1,2],fontPolicy,verifyArtifactToolImport:true,receiptPath:workspaceDir+'/.kg_intro/glossary-report.json'})


