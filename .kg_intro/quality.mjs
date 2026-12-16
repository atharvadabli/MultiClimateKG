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
const result='kg_quality/results/summary.json and each regional diagnostics.json'
const review='kg_quality/reviews.csv and regional claim_review.json'
const code='kg_quality/audit.py, functions audit and run'
const other='Färber et al., Linked Data Quality of DBpedia, Freebase, OpenCyc, Wikidata, and YAGO. https://doi.org/10.3233/SW-170275'
const rule='W3C SHACL, validation reports. https://www.w3.org/TR/shacl/#validation-report'
function page(t,u,rows,widths,h,foot,cue,...sources){
 start(t,u.replace(/\.$/, ""));table(rows,widths,145,h,22)
 line(foot,43,610,1190,98,false,24);notes([cue],...sources)
}
s.background.fill='#F1F3F4'
txt('ClimateKG quality assessment',62,196,1180,105,66,true,ink,'Title')
txt('How well do regional graphs capture the effects of land use and land cover on weather and climate?',65,322,1110,155,38,false,'#384F60','Subtitle')
line('A pilot study of India’s hot semi-arid (BSh) and humid subtropical (Cwa) regions',65,576,1170,80,false,26)
notes(['If a graph says irrigation cooled the air, how can we check what the original study actually found? The five dimensions come from the survey. The measures and review rules here are specific to ClimateKG.'],survey,other)
page('Five questions for each regional graph','ClimateKG adapts the five dimensions in the knowledge graph quality survey by Xue and Zou.',[
['Dimension','Question for climate research','How to check it'],
['Accuracy','Does the paper support the finding?','Read the cited text. Check the effect, its size and what caused it.'],
['Consistency','Do the graph links agree?','Check the starting and ending States, study setting and evidence IDs.'],
['Completeness','Which findings or conditions are missing?','Look for missing details, then compare with an independent reading of the paper.'],
['Timeliness','Does the graph include recent work?','Verify publication dates and check for new papers on the same land change.'],
['Redundancy','Have we counted one study twice?','Check repeated Claims and compare article identifiers across regions.']],[204,446,546],72,'A Claim records a finding. A State records what changed and how. A Context describes where and when the finding applies.','The survey does not prescribe this scorecard. A weighted total could hide a serious evidence error. Read all five results separately.',survey,other)
page('What the two graphs contain','The audit checked 24 regional paper records and 325 Claims. Some of the same studies appear in both graphs.',[
['Test','BSh','Cwa','What the numbers mean'],
['Accuracy review','4 Claims','3 Claims','An AI pilot examined seven Claims. Overall accuracy remains unknown.'],
['Consistent links','157 of 157','168 of 168','All Claims passed the selected link checks.'],
['Contexts with a Facet','78 of 83','90 of 91','Six settings lack a directly attached detail.'],
['Recent year on file','2 of 12','1 of 12','Stored years in 2022–2026, excluding known conflicts. Other years need checking.'],
['Extra copies of Claims','0 of 157','0 of 168','No exact repeats under the matching rule. Different wording can hide duplicates.']],[264,146,146,640],72,'Five article identifiers appear in both graphs. Check those studies before counting independent evidence across India.','Separate a region’s paper records from unique publications. Every Claim leads to nonempty text. This does not establish that the text supports the whole Claim.',result,review,code)
page('Accuracy depends on what the passage supports','The pilot compared seven Claims with their cited passages from two papers. It was a targeted check.',[
['Case','What the passage reports','What the reviewer can conclude'],
['BSh irrigation simulation','In one grid cell, full irrigation raised annual evapotranspiration (water loss from soil and plants) by 78% compared with no irrigation.','The passage supports this comparison. It cannot tell us how much water loss would change across the whole region.'],
['Cwa temperature study','For the rabi crop, the peak-season maximum fell from 31.7°C to 31.4°C between two periods.','The values match. This passage alone does not show that irrigation caused the decline.'],
['Pilot decisions','BSh had three supported Claims and one unclear abbreviation.','Cwa had three partly supported Claims. The numbers matched more clearly than the explanations.']],[217,470,509],109,'For a full review, two people should check each sampled Claim independently. Keep uncertain cases visible and resolve disagreements before reporting a rate.','The examples are BSh P000007_CL007 and Cwa P000001_CL001. The BSh simulation concerns a grid cell in the Indo-Gangetic Plain. Folder membership alone does not establish regional applicability. The sample cannot rank the regions.',review,'BSh P000007:S12:P0059 and Cwa P000001:S07:P0053 in source_blocks.parquet',survey)
page('Consistency and completeness need different checks','A Claim can link to the right records while leaving out a condition that changes the result.',[
['Check','What the script does','What needs scientific review'],
['Consistency','Matches each Claim to its paper, two States, scope, evidence and listed Facets.','If two findings disagree, compare seasons, locations and scale before calling either one wrong.'],
['Completeness','Counts Contexts with at least one direct Facet. A Facet describes one detail, such as soil moisture.','Review five BSh Contexts and one Cwa Context without direct Facets. Check whether a parent Context supplies the detail.'],
['Missing findings','The graph alone cannot tell us which findings the extraction missed.','List the expected findings from the papers first. Divide the number found in the graph by the number on that list.']],[211,473,512],110,'Keep land surface temperature separate from air temperature. A cooling effect at the surface does not by itself establish cooler air two metres above ground.','Record null effects and reversals as separate reference findings. Connectivity checks follow the idea of constraint reports. The script uses Python and Parquet, not a SHACL engine.',result,code,rule,'land_atmosphere_kg_query_pipeline.md, sections 27 and 31')
page('Publication dates and repeated studies','A study can use old observations and still be a recent publication. The two dates serve different purposes.',[
['Test','What the audit found','How to handle it'],
['Timeliness','BSh P000011 lists 2000. The journal shows 2023. Cwa P000002 lists 1981. The journal shows 2022.','Verify the publication year against the journal. Keep the observation period in the study Context.'],
['New literature','The pilot uses 2022–2026 as a five-year screen. It has no independent list of recent eligible papers.','Build that list for each region and land change. Report how many of those papers the graph includes.'],
['Redundancy','The 24 PDF files have different file hashes. Five likely article matches share a DOI across regions.','Check the title and DOI, the article identifier. Count one study once nationally while keeping its regional links.']],[217,479,500],111,'Older studies still matter for long-term change. A shared study can support two regional graphs without providing two independent pieces of evidence.','The two year checks were targeted, not random. The first-page DOI search generates candidates. Confirm each DOI belongs to the article rather than a cited source.',result,'kg_quality/dates.json. BSh P000011 and Cwa P000002, source/paper.pdf, page 1.',code)
page('How the audit script works','Pseudocode describes the steps in everyday words. The script reads the graphs without changing them.',[
['Step','Pseudocode','Why it matters'],
['1. Find regions','FOR each region, IF no graph exists, record “no graph” and continue.','A missing graph has no score.'],
['2. Check links','FOR each Claim, match its IDs to the paper, conditions, States and passages.','Save the Claim ID and the reason for every failed check.'],
['3. Review evidence','Show the Claim beside its text. Use a saved decision only if the record still matches.','Changed evidence needs a fresh review.'],
['4. Count gaps','Count missing Facets, screen dates and group matching Claims and studies.','Keep possible duplicates for review.'],
['5. Save results','Write a regional report and a summary across regions.','Each number leads back to the records that produced it.']],[222,529,445],73,'Run python -B kg_quality/audit.py from the project folder. Open kg_quality/results/summary.json for the results.','The detailed files are diagnostics.json and claim_review.json. The reason and reviewer are in reviews.csv. Rerun the audit after changes.',code,'kg_quality/README.md')
page('How to extend the audit across India','Two of seven regional folders contain graphs. The other five have no graph to score yet.',[
['Stage','What to do','What to report'],
['Define the scope','Choose relevant land changes, seasons and outcomes for each region before reviewing results.','Show which combinations have local evidence, transferred evidence or no study yet.'],
['Check a sample','Include different papers, methods and seasons. Check cooling, warming and no change.','Report supported, partial, unsupported and unclear findings, with sample sizes.'],
['Test an answer','Ask whether irrigation affects summer air temperature. Trace the answer to Claims and passages.','Check that the evidence fits the place and season. Record when the graph should say it lacks evidence.'],
['Repeat the review','Add new studies, check dates and rerun the same tests for each graph version.','Show regional results separately. Count shared studies once in a national summary.']],[227,482,487],89,'Next regions include tropical monsoon, tropical savanna, hot desert, highland and High Himalaya. Folder coverage alone cannot establish nationwide scientific coverage.','Apply the same core tests in each region. Select the target conditions before scoring. A missing study is a research gap only after a documented search. A missed result from an indexed paper is an extraction gap.',result,'climatekg/runtime/india_koppen/regions/','land_atmosphere_kg_query_pipeline.md, sections 31, 36, 46 and 54',other)
for(let [i,slide] of p.slides.items.entries())fs.writeFileSync('.kg_intro/qa'+i+'.png',new Uint8Array(await(await p.export({slide,format:'png',scale:1})).arrayBuffer()))
let workspaceDir=process.cwd(),candidatePath=workspaceDir+'/.kg_intro/quality_audit.pptx',d='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/'
await(await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({workspaceDir,candidatePath,finalPath:workspaceDir+'/ppt_outputs/ClimateKG_quality_audit.pptx',pythonExecutable:'C:/Users/DELL/AppData/Local/Programs/Python/Python313/python.exe',integrityValidatorPath:d+'inspect_presentation_package_integrity.py',layoutValidatorPath:d+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...[2,3,4,5,6,7,8].flatMap(i=>['--require-native-table-slide',String(i)])],requiredNativeTableOwnerSlides:[2,3,4,5,6,7,8],fontPolicy,verifyArtifactToolImport:true,receiptPath:workspaceDir+'/.kg_intro/quality_audit-report.json'})


