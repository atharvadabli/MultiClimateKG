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
const survey='Xue and Zou, Knowledge Graph Quality Management: A Comprehensive Survey, sections 2.2.2, 2.4 and 2.5.3, pp. 3–5. https://doi.org/10.1109/TKDE.2022.3150080'
s.background.fill='#FFFFFF'
txt('Five ways to check the quality of ClimateKG',40,17,1210,56,42,true,ink,'Title')
txt('How well does the graph explain the effects of land use and land cover changes on local weather and climate?',41,77,1200,54,22,false,'#344C59','Subtitle')
let rows=[
['Parameter','What it means for ClimateKG','How to check it using irrigation studies'],
['Accuracy','Each finding must match the paper on what changed, what the study measured and how large the effect was.','A simulation using irrigation census data found 0.42°C of land surface cooling. Reporting this as a drop in air temperature would change the finding.'],
['Consistency','When results differ, the graph must keep each result tied to the place, season and conditions that explain the difference.','In the Krishna Basin, stations in irrigated areas recorded cooler winters but no significant March–May temperature trend. Keep both seasons separate.'],
['Completeness','The graph should capture every relevant finding, including opposite effects and cases where the study found no clear change.','One irrigation experiment found less extreme dry heat but more extreme humid heat. Check that both results appear. “Irrigation reduces heat” leaves out half the finding.'],
['Timeliness','Check whether the evidence fits current land and water use at the site and whether newer studies change the conclusion.','Irrigation expanded in the Krishna Basin during 1960–1990 and then stabilized. Check recent land maps and studies before applying the earlier trend to today’s basin.'],
['Redundancy','The graph should count each estimate once, even if several records describe it. Separate outcomes from one study still matter.','Two records cite the same drop in heat flow from land to air in the Krishna Basin. Count that estimate once, even if the records use different words.']]
let heights=[47,103,103,103,103,103]
let t=s.tables.add({rows:6,columns:3,left:40,top:115,width:1200,height:562,columnWidths:[180,460,560],values:rows})
t.borders.assign({style:'solid',width:1,fill:'#FFFFFF'})
rows.forEach((r,i)=>{t.rows[i].height=heights[i];r.forEach((v,j)=>{let c=t.getCell(i,j);c.fill=i?i%2?'#EDF2F4':'#F7F9FA':'#253D4B';c.margins={left:12,right:10,top:2,bottom:2};c.anchor='center';c.text.style={typeface:'Arial',fontSize:20,bold:!i||!j,alignment:'left',color:i?'#162C38':'#FFFFFF'}})})
txt('The five dimensions come from Xue and Zou’s Knowledge Graph Quality Management survey. The examples come from the BSh and Cwa graphs.',41,688,1198,25,14,false,'#455965','Source')
notes(['Start with the decision. Would expanded irrigation make hot days less dangerous? The answer depends on which heat measure we use.','Accuracy compares the graph with a paper. Consistency tests whether the graph keeps contrasting settings separate. Completeness starts from a list of relevant paper findings and checks what the graph missed.','For timeliness, distinguish the study period from the publication year. For redundancy, compare the experiment, land change, season, outcome and source passages before counting independent support.','The same questions apply to other land changes. When comparing conversion to built-up land with conversion to irrigated land, preserve the original cover, the new cover and the affected area.'],survey,'ClimateKG Cwa P000002, CL002 and CL005–006, SourceBlocks S01:P0018 and S01:P0024.','ClimateKG BSh P000003, CL009–010, SourceBlocks S13:P0113 and S17:P0144. CL007, CL008 and CL013, SourceBlocks S00:P0004 and S12:P0105.','kg_quality/LULC_framework.md and kg_quality/lulc_cases.json')
fs.writeFileSync('.kg_intro/five.png',new Uint8Array(await(await p.export({slide:s,format:'png',scale:1})).arrayBuffer()))
let workspaceDir=process.cwd(),candidatePath=workspaceDir+'/.kg_intro/five_parameters.pptx',d='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/'
await(await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({requestedSlideCount:1,workspaceDir,candidatePath,finalPath:workspaceDir+'/ppt_outputs/ClimateKG_five_parameters.pptx',pythonExecutable:'C:/Users/DELL/AppData/Local/Programs/Python/Python313/python.exe',integrityValidatorPath:d+'inspect_presentation_package_integrity.py',layoutValidatorPath:d+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...[1].flatMap(i=>['--require-native-table-slide',String(i)])],requiredNativeTableOwnerSlides:[1],fontPolicy,verifyArtifactToolImport:true,receiptPath:workspaceDir+'/.kg_intro/five_parameters-report.json'})
