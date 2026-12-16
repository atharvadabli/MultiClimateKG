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
function page(title,subtitle,rows,widths,source,cues,refs){
 start(title,subtitle,p.slides.items.length===1 && s.tables.items.length===0)
 let heights=[54,101,101,101,101,101]
 let t=s.tables.add({rows:6,columns:widths.length,left:40,top:119,width:1200,height:559,columnWidths:widths,values:rows})
 t.borders.assign({style:'solid',width:1,fill:'#FFFFFF'})
 rows.forEach((r,i)=>{t.rows[i].height=heights[i];r.forEach((v,j)=>{let c=t.getCell(i,j);c.fill=i?i%2?'#EDF2F4':'#F7F9FA':'#253D4B';c.margins={left:11,right:10,top:1,bottom:1};c.anchor='center';c.text.style={typeface:'Arial',fontSize:20,bold:!i||!j,alignment:'left',color:i?'#162C38':'#FFFFFF'}})})
 txt(source,41,687,1198,26,14,false,'#455965','Source')
 notes(cues,survey,...refs)
}
page('Five quality checks for land use and climate effects','Can ClimateKG explain how a change in land use or land cover (LULC) affects local weather and climate?',[
['Parameter','What it means for a LULC effect','What to check in ClimateKG'],
['Accuracy','The graph records what the land was like before and after the change, which climate variable it affected and by how much.','Check the direction, size and units of the effect against the source. Did a change in irrigation cool the land surface, the air above it or both?'],
['Consistency','The graph keeps each climate response tied to the season, location and land conditions under which it occurred.','If rainfall rises in one area and falls in another after irrigation expands, check that each result points to the correct area.'],
['Completeness','The graph captures all relevant effects of a land change, including opposite effects and cases with no clear change.','Check each affected variable separately. If irrigation reduces dry heat but increases humid heat, the graph must preserve both results.'],
['Timeliness','The land cover, water supply and climate conditions behind an effect still apply to the period in the question.','Compare dated land maps and irrigation records with the target period. For advice today, check whether newer climate evidence changes the answer.'],
['Redundancy','The graph counts each estimate of a land change’s effect on a climate variable once, even if it appears in several records.','Compare the land change, location, period, variable and original data. Keep independent measurements separate and flag repeated estimates.']
],[177,490,533],'ClimateKG adapts the five quality dimensions in the knowledge graph survey by Xue and Zou to land use and climate effects.',
['Start with the original land cover and what replaced it. If management changes while the cover stays the same, record the change in management.','Use the Transition and its two Contexts for the comparison. Read the Claim, its States and the exact SourceBlocks for the outcome. Check the relevant Facets for conditions that could change the result.','Keep a measured lack of significance separate from a missing observation. Check whether the source describes a model response or an association before using causal language.'],['land_atmosphere_kg_problem_statement.md, sections 1–4 and 7–10.','kg_quality/LULC_framework.md'])
page('How the five checks apply to land and climate data','Each example links a specific land change to the affected variable and shows what the graph must preserve',[
['Parameter','Land use or land cover change','Climate variable affected','What the graph must preserve'],
['Accuracy','Wetlands and cropland become built-up land near Kolkata.','Regional air temperature','The urban expansion simulation reports warming of 1.2–4°C. Keep the range and label it as a model result.'],
['Consistency','River interlinking expands the irrigated area in India.','September rainfall','The simulation shows less rain in parts of Odisha and more in parts of Bihar. Keep the two locations separate.'],
['Completeness','The model compares irrigated and unirrigated land in the Indo-Gangetic Plain.','Extreme dry heat and humid heat','Before the monsoon, extreme dry heat fell by less than 1°C while extreme wet-bulb temperature rose by 0.22°C.'],
['Timeliness','Irrigation expands in the Krishna Basin and later stabilizes.','Sensible heat flux (heat flow from land to air)','Irrigation reduced heat flow in 1960–1990. In 1990–2005, the trend in heat flow due to irrigation was no longer significant. Check which phase fits today.'],
['Redundancy','Two graph records describe the same Krishna Basin irrigation expansion.','Rate of change in heat flow from land to air','Both records report a decline of 3.4–5.0 watts per square metre per decade. Count this as one estimate of the effect.']
],[175,318,232,475],'Examples come from the ClimateKG hot semi-arid and humid subtropical graphs. The speaker notes identify each Claim and its supporting passages.',
['The urban scenario compares a modelled conversion with the original land cover. It does not predict the effect of any individual construction project.','The heat extremes refer to the 95th percentiles of daily maximum temperature and daily wet-bulb temperature. Wet-bulb temperature reflects both heat and moisture.','The Krishna Basin values describe the irrigation contribution to heat flow. A change in watts per square metre cannot be read as a temperature change. Current transfer requires local evidence.'],['Cwa P000011_CL001, T001, S05:P0016 and S16:P0074.','Cwa P000010_CL001 and CL002, S03:P0040, S03:P0042 and S03:P0043.','Cwa P000002_CL005 and CL006, T004, S01:P0024.','BSh P000003_CL007, CL008 and CL013, S00:P0004 and S12:P0105.'])
for(let [i,slide] of p.slides.items.entries())fs.writeFileSync('.kg_intro/two'+i+'.png',new Uint8Array(await(await p.export({slide,format:'png',scale:1})).arrayBuffer()))
let workspaceDir=process.cwd(),candidatePath=workspaceDir+'/.kg_intro/LULC_five_checks.pptx',d='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/'
await(await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({requestedSlideCount:2,workspaceDir,candidatePath,finalPath:workspaceDir+'/ppt_outputs/ClimateKG_LULC_five_checks.pptx',pythonExecutable:'C:/Users/DELL/AppData/Local/Programs/Python/Python313/python.exe',integrityValidatorPath:d+'inspect_presentation_package_integrity.py',layoutValidatorPath:d+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...[1,2].flatMap(i=>['--require-native-table-slide',String(i)])],requiredNativeTableOwnerSlides:[1,2],fontPolicy,verifyArtifactToolImport:true,receiptPath:workspaceDir+'/.kg_intro/LULC_five_checks-report.json'})
