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
const S='kg_quality/results/lulc_review.json and kg_quality/lulc_cases.json'
const B='BSh P000003, '
const C='Cwa P000002, '
const guide='kg_quality/LULC_framework.md'
const g='GeoKG quality assessment framework. https://doi.org/10.1080/10095020.2024.2403785'
const graph='kg_quality/results/summary.json'
const master=p.masters.add('ClimateKG methods')
const layout=p.layouts.add('Methods and examples')
layout.setParentLayoutId(master.id)
const slot=(name,type,index,top,height,fontSize,bold,color)=>defineLayoutSlot(layout,{name,type,index,position:{left:48,top,width:1184,height},style:{typeface:'Arial',fontSize,bold,color,insets:{left:0,right:0,top:0,bottom:0}}})
const titleSlot=slot('Title','title',0,28,56,42,true,ink)
const subSlot=slot('Subtitle','subtitle',1,94,64,24,false,'#415663')
function body(title,sub){
 sub=sub.replace(/[.]$/,'')
 if(/[.]$/.test(title)||/[.]$/.test(sub))throw Error(title)
 s=p.slides.add({layoutId:layout.id});s.background.fill='#FFFFFF'
 fillLayoutSlot(s,titleSlot,title);fillLayoutSlot(s,subSlot,sub)
}
function grid(rows,widths,top,h,sz=23.333333333333332){
 const t=s.tables.add({columns:widths.length,rows:rows.length,left:48,top,width:1184,height:52+(rows.length-1)*h,columnWidths:widths,values:rows})
 t.borders.assign({style:'solid',width:1,fill:'#FFFFFF'})
 rows.forEach((r,i)=>{t.rows[i].height=i?h:52;r.forEach((v,j)=>{const c=t.getCell(i,j);c.fill=!i?'#213C49':i%2?'#EDF3F4':'#F7F9FA';c.margins={left:14,right:12,top:2,bottom:2};c.anchor='center';c.text.style={typeface:'Arial',fontSize:sz,bold:!i||!j,alignment:'left',color:i?ink:'#FFFFFF'}})})
}
function method(t,sub,formula,steps,note,cues,refs){
 body(t,sub)
 txt(formula,48,162,1184,66,30,true,teal,'Formula')
 grid([['Pseudocode','What to do'],...steps],[320,864],242,76)
 txt(note,48,618,1180,85,23.333333333333332)
 notes(cues,survey,guide,...refs)
}
function example(t,sub,rows,result,interpret,cues,refs){
 body(t,sub)
 grid(rows,[232,540,412],161,102,22)
 txt(result,48,550,1190,54,32,true,teal,'Calculation')
 txt(interpret,48,613,1180,93,24)
 notes(cues,S,...refs)
}
s.background.fill='#102E3C'
txt('How we evaluate ClimateKG',58,151,1170,105,72,true,'#FFFFFF','Title')
txt('Five checks for how land use and land cover changes affect local weather and climate',62,282,1140,164,42,false,'#D5EAE6','Subtitle')
txt('Examples from two regional knowledge graphs in India',64,535,1148,55,30,true,'#FFFFFF')
txt('BSh covers hot semi-arid areas. Cwa covers humid subtropical areas.',64,594,1160,60,26,false,'#D5EAE6')
notes(['Ask whether irrigation cools a district. A result about the land surface cannot by itself tell us how the air feels. The answer depends on the variable, season and location.','A Claim is a finding. A Context describes the setting. A Facet is one detail about it. A Transition records what changed. A SourceBlock is a passage we can check.','The survey supplies the five dimensions. We propose the formulas for ClimateKG. The pseudocode describes a review procedure. The current script verifies saved judgments against graph records and tallies them.'],survey,g,guide,'kg_quality/lulc_review.py')
method('1. Accuracy of a land-use finding','Does the cited passage support what changed on the land and what happened to the climate variable?',
'Accuracy = (fully supported Claims ÷ all reviewed Claims) × 100',[
['FOR each Claim','Open the cited passage. Identify the original land cover or management practice and what replaced it.'],
['COMPARE the effect','Match the climate variable, direction, size and units. Check the season, location and whether the result came from a simulation.'],
['IF the evidence fits','Count a full match only when the passage supports every important detail, including any statement about cause.'],
['ELSE record the gap','Label the Claim partly supported, unsupported or unclear. Record the reason and keep it in the denominator.']],
'A correct number can still describe the wrong variable. Land surface temperature and air temperature answer different questions.',
['Begin with the graph and work back to the source. Check both the Claim description and its starting and ending States. Read the full table header if the units are unclear.','A finding can be accurate for its original setting but unsuitable for a new site. Record that transfer decision separately.','Report the number reviewed alongside the number available. This strict percentage includes unclear cases in the denominator.'],['Scientific claim verification and evidence. https://aclanthology.org/2020.emnlp-main.609/'])
example('Accuracy in the BSh and Cwa graphs','The pilot compared seven Claims with their cited passages. Six matched all the details under review.',[
['Location','What the evidence says','Review decision'],
['BSh\nKrishna Basin','At irrigated stations, maximum air temperature showed no significant March–May trend. In winter it fell 0.19°C per decade.','2 of 2 matched. Both Claims describe station comparisons and keep the seasons separate.'],
['Cwa\nIndo-Gangetic Plain','Simulated land surface cooling was 2.07°C with model estimates of irrigation and 0.42°C with census data.','4 of 4 matched. Two Claims cover surface cooling. Two more cover dry and humid heat.'],
['Cwa\nNorthwest India','Peak rabi season maximum air temperature fell from 31.7°C to 31.4°C between the two periods.','0 of 1 fully matched. The values agree, but this passage alone cannot establish the cause.']],
'Pilot accuracy = (2 + 4 + 0) ÷ 7 × 100 = 85.71%',
'One Claim had partial support. These seven examples cannot establish accuracy across all 325 Claims.',
['Both simulated cooling estimates use the same no-irrigation baseline. Do not assign the larger estimate to census-based irrigation.','The two additional Claims record a decline of less than 1°C in the dry heat measure and a 0.22°C rise in the wet-bulb measure.','The partial case links the decline to irrigation. The cited passage establishes a before-and-after comparison. A stronger attribution needs separate evidence.'],[B+'CL009 and CL010, S13:P0113 and S17:P0144.',C+'CL001, CL002, CL005 and CL006, S01:P0018 and S01:P0024.','Cwa P000001_CL001, S07:P0053.'])
method('2. Consistency across seasons and places','When the same land change has different effects, does the graph keep the right conditions with each result?',
'Consistency = (correctly handled pairs ÷ all reviewed pairs) × 100',[
['FOR each pair','Select two related Claims. Identify the original and final land cover, the weather variable and how each paper measured it.'],
['COMPARE conditions','Check the season, soil moisture, location and scale. For rainfall, distinguish where irrigation expanded from where rain changed.'],
['IF the results differ','Count a pass if the graph preserves the difference in conditions or shows a genuine disagreement with evidence for both sides.'],
['ELSE check for errors','Even if the signs agree, check for mixed locations or incompatible methods. Flag unclear pairs and keep them in the denominator.']],
'Two results can point in opposite directions and both be correct. The graph must show where each one applies.',
['Define the contrast pairs before scoring. If important conditions are missing, record the uncertainty and do not infer a mismatch.','For a chain of Claims, check environmental compatibility before connecting steps. Path consistency equals coherent multi-step paths divided by reviewed multi-step paths, times 100.','The separate link check passed for 157 of 157 BSh and 168 of 168 Cwa Claims. It checks IDs and links, not the scientific meaning.'],[g,graph,'land_atmosphere_kg_query_pipeline.md, sections 27, 31 and 34–37.'])
example('Consistency in three pairs of land effects','Two pairs keep their conditions clear. One rainfall comparison needs a closer check of the affected area.',[
['Comparison','What differs between the results?','Review decision'],
['BSh\nStation temperatures','Irrigated stations showed a winter cooling trend. The March–May trend was too uncertain to establish cooling.','Pass. The Claims identify each season, so winter cooling stays separate from spring conditions.'],
['Cwa\nLand near Kolkata','The model showed warming when buildings replaced wetlands and cropland. Expanding irrigated cropland cooled most areas slightly.','Pass. The two scenarios start from the same baseline but end with different land cover.'],
['Cwa\nSeptember rainfall','With irrigation expansion through river interlinking, rainfall fell in parts of Odisha and rose in parts of Bihar.','Needs review. Both Claims refer broadly to eastern India. Check the receiving area before local use.']],
'Pilot consistency = 2 ÷ 3 × 100 = 66.67%',
'The rainfall pair needs more precise location information. Its opposite signs alone give no reason to discard either finding.',
['The Krishna Basin Claims share Transition T003. Their descriptions preserve the seasonal distinction. In Kolkata, T001 and T002 identify different land conversions.','The rainfall Claims share Context C005. Check the original figure, the named areas and whether the statistic is the mean or median. No directional recommendation follows from the regional label alone.'],[B+'CL009–010, S13:P0113 and S17:P0144.','Cwa P000011_CL001 and CL006, S05:P0016, S16:P0074–0076.','Cwa P000010_CL001 and CL002, S03:P0040, S03:P0042 and S03:P0043.'])
method('3. Completeness of the climate evidence','Which effects of a land change would someone miss if they read only the graph?',
'Completeness = (findings captured ÷ reference findings) × 100',[
['FIRST read the paper','Before opening the graph, list each relevant land change, climate outcome and setting. Include cases with no significant change.'],
['FOR each finding','Look for a Claim that records the same comparison, variable and result. Check its supporting passage and conditions.'],
['IF a match exists','Count the reference finding once, even if several Claims describe it. Check whether a broader Context supplies any missing details.'],
['ELSE log what is missing','If the paper reports a finding and the graph omits it, record a gap. If the paper never measured it, leave it off the reference list.']],
'Accuracy starts with a Claim and checks the paper. Completeness starts with the paper and checks what the graph captured.',
['Use independent reviewers to build a reference list for a full evaluation. Our pilot uses deliberately selected examples.','For conditions, divide material conditions captured by conditions the paper reports. For mechanisms, divide supported steps captured by steps explicitly reported. Multiply each ratio by 100.','If the Claim exists but does not appear in search results, log a retrieval issue separately. Never invent an intermediate step to complete a chain.'],['Re-DocRED and missing relations. https://aclanthology.org/2022.emnlp-main.580/'])
example('Completeness across four seasons and two areas','The reference list contains four station comparisons and two regional tests of a land–temperature relationship.',[
['Reference case','What the original passage reports','What the graph captured'],
['BSh\nKrishna Basin','The temperature table compares irrigated and unirrigated stations in four periods around the year, including the monsoon.','4 of 4. The graph has separate Claims for December–February, March–May, June–August and September–November.'],
['Cwa\nUttar Pradesh and Bihar','A satellite analysis found no significant link between water loss from soil and plants and daytime land surface temperature.','1 of 1. The Claim records the result. An inconclusive test cannot rule out every possible effect.'],
['Cwa\nPunjab and Haryana','The same test found a significant link here. The source passage describes both groups of states.','0 of 1. None of the eight Claims from this paper records this second regional result separately.']],
'Pilot completeness = (4 + 1 + 0) ÷ 6 × 100 = 83.33%',
'The missing result matters. A reader could otherwise assume the finding for Uttar Pradesh and Bihar also applies to Punjab and Haryana.',
['The BSh table lists four seasonal comparisons, not four separate papers. For the Cwa paper, the variable is evapotranspiration, which combines evaporation and water released by plants.','CL008 records the first test. CL007 deals with aerosols. Statistical significance in the second region gives no estimate of the size of cooling. Verify eligibility before adding a new Claim.'],[B+'S17:P0144 and CL009–012.',C+'S01:P0029 and all eight Claims, especially CL007 and CL008.'])
method('4. Timeliness of evidence for a local decision','Do the land cover, water supply and climate conditions still fit the period in the question?',
'Timeliness = (verified applications ÷ applications assessed) × 100',[
['FOR each local question','Record the place, target year, season and planned land change. Find the dates of the land maps and weather observations.'],
['COMPARE the periods','Check whether irrigation was expanding or stable. Compare the current land cover and water supply with the original conditions.'],
['CHECK newer evidence','Record when you searched for newer findings or corrections about the same intervention, climate variable and setting.'],
['COUNT a verified case','Count a pass only if the periods fit and the literature check is complete. If no applications were assessed, report “not assessed”.']],
'One application means using a finding for a specific place and time. The publication year alone cannot establish that the finding still applies.',
['Keep missing evidence separate from an actual mismatch. If the original question concerns a historical period, use data for that period.','Temporal details coverage equals findings with required dates divided by time-dependent findings reviewed. Literature update coverage equals eligible new works indexed divided by eligible new works found in a dated search. Multiply each by 100.','For current applications, retain unresolved cases in the denominator and report them separately.'],['W3C Spatial Data on the Web Best Practices. https://www.w3.org/TR/sdw-bp/'])
example('What the dates tell us about irrigation','Both graphs describe past conditions. A present-day recommendation needs a separate local check.',[
['Place and period','What the graph records','What we still need to know'],
['BSh\n1960–1990','As irrigation expanded in the Krishna Basin, heat flow from land to air fell by 3.4–5.0 watts per square metre per decade.','Is irrigation expanding at the target site? The rate measures heat flow, not degrees of cooling.'],
['BSh\n1990–2005','Irrigated area stabilized. The trend in heat flow due to irrigation was no longer statistically significant.','Which phase best fits the target period? A stable area may behave differently from an expanding one.'],
['Cwa\n2004–2016','The Indo-Gangetic Plain simulation examined pre-monsoon heat. April and May were the main months of interest.','Check local irrigation amounts and water availability for the target season, then check newer evidence.']],
'BSh historical periods recorded = 2 ÷ 2 × 100 = 100%',
'Present-day applicability remains unassessed in both regions. The two recorded periods tell us when the original results applied.',
['Only the two BSh phases enter the calculation. The Cwa row illustrates how to check dates in another graph. Its simulation used February and March as preparation months.','The evidence does not establish current land use. A missing current evaluation gives no percentage, including zero.'],[B+'F012, F014, CL013 and CL008, S00:P0004 and S12:P0105.',C+'F001 and F007, S01:P0017, S02:P0036 and S01:P0024.'])
method('5. Redundancy in evidence for a climate effect','Do several records make one estimate look like independent evidence from several experiments?',
'Redundancy = [(N − U) ÷ N] × 100',[
['SET N','Count all mentions of an effect in the evidence you are reviewing. One Claim can contain more than one estimate.'],
['GROUP possible repeats','Compare the original data, intervention, baseline, weather variable, place, period and units. Read the source passages before deciding.'],
['SET U','Count distinct estimates. Keep different outcomes, different seasons and independent experiments separate.'],
['CALCULATE N − U','Subtract the distinct estimates from all mentions. Divide the extra mentions by N and multiply by 100. Lower values mean less repetition.']],
'Keep the original records so a reader can trace the evidence. Count a repeated estimate only once when weighing support for an answer.',
['The unit is a particular estimate. An experiment can produce several valid findings. Check data lineage even if two publications have different titles.','If candidate matches remain unverified, report the unresolved count separately. When N is zero, leave the rate unassessed.'],['Cochrane Handbook, chapter 4, section 4.6.2. https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04'])
example('When two Claims count as one estimate','The BSh example repeats one estimate. The Cwa example gives two different outcomes from one experiment.',[
['Evidence group','What the Claims say','How to count it'],
['BSh\nHeat flow','Two Claims use the same passages for the same decline of 3.4–5.0 watts per square metre per decade during irrigation expansion.','2 mentions, 1 distinct estimate. Keep both records and review why their causal labels differ.'],
['Cwa\nDry and humid heat','Before the monsoon, extreme dry heat fell by less than 1°C. The extreme wet-bulb temperature rose by 0.22°C.','2 mentions, 2 distinct outcomes. The experiment measured different kinds of heat.'],
['Across regions\nPublication overlap','Five article identifiers appear in both collections. Their PDF files differ, so the file contents alone cannot settle identity.','Check titles, authors and experiments before counting independent sources across India.']],
'BSh example = (2 − 1) ÷ 2 × 100 = 50%     Cwa example = 0 ÷ 2 = 0%',
'These percentages describe the two example groups only. Neither percentage measures redundancy across an entire regional graph.',
['For BSh, CL007 and CL013 differ in wording and relation type, yet repeat one irrigation estimate. Keep any additional aerosol comparison as separate information.','In Cwa, the 95th percentile of daily maximum temperature and the 95th percentile of wet-bulb temperature measure different effects. Humidity matters for the second.','Five shared DOI candidates need verification. The current pilot does not treat every match as a confirmed duplicate.'],[B+'CL007 and CL013, S00:P0004 and S12:P0105.',C+'CL005 and CL006, S01:P0024.',graph])
body('What the pilot tells us about ClimateKG','The pilot used selected examples from the two graphs. It cannot rank the regions or give a national score.')
grid([['Measure','Result in the selected cases','Next check before wider use'],
['Accuracy','6 of 7 Claims matched. One passage left the cause uncertain.','Review the remaining Claims against the original passages.'],
['Consistency','2 of 3 pairs were clear. One rainfall result needed better location details.','Test whether every step in a longer explanation fits the same setting.'],
['Completeness','5 of 6 findings appeared in the graph. One regional result was missing.','Build a reference list independently for each land change and climate variable.'],
['Timeliness','Both BSh periods appeared. Current local use remains unassessed.','Check dated land maps, local water supply and newer climate evidence.'],
['Redundancy','One pair repeated an estimate. Another pair measured different outcomes.','Verify the underlying experiments before counting independent support.']],[214,470,500],148,78,22)
txt('The next priority is to test longer explanations. All 320 saved paths across 16 benchmark questions contained just one Claim each.',48,611,1170,95,24)
notes(['The two graphs contain 157 BSh Claims and 168 Cwa Claims. A full review could cover all 325. These targeted AI checks are a worked example, not independent validation.','The path count covers 160 entries in each regional matrix. A multi-step test should check whether a land change affects a weather outcome through supported intermediate processes.','Keep each result separate. The denominators differ, and only redundancy improves when its rate falls.'],S,graph,'bsh_runs/bsh-20261019T-matrix/q/BQ01 through BQ08, query_report.json, paths.','Cwa queries/matrix_20261016, eight query_report.json files, paths.')
for(let [i,slide] of p.slides.items.entries())fs.writeFileSync('.kg_intro/method'+i+'.png',new Uint8Array(await(await p.export({slide,format:'png',scale:1})).arrayBuffer()))
let workspaceDir=process.cwd(),candidatePath=workspaceDir+'/.kg_intro/evaluation_methods.pptx',d='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1214.11506/skills/presentations/container_tools/'
await(await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({workspaceDir,candidatePath,finalPath:workspaceDir+'/ppt_outputs/ClimateKG_evaluation_methods.pptx',pythonExecutable:'C:/Users/DELL/AppData/Local/Programs/Python/Python313/python.exe',integrityValidatorPath:d+'inspect_presentation_package_integrity.py',layoutValidatorPath:d+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...[2,3,4,5,6,7,8,9,10,11,12].flatMap(i=>['--require-native-table-slide',String(i)])],requiredNativeTableOwnerSlides:[2,3,4,5,6,7,8,9,10,11,12],fontPolicy,verifyArtifactToolImport:true,receiptPath:workspaceDir+'/.kg_intro/evaluation_methods-report.json'})
