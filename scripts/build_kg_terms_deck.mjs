import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const workspaceDir = "C:\\Users\\DELL\\Desktop\\climatekg-main";
const skillDir = "C:\\Users\\DELL\\.codex\\plugins\\cache\\openai-primary-runtime\\presentations\\26.1117.11355\\skills\\presentations";
const buildDir = path.join(workspaceDir, ".ppt_kg_terms_build");
const outputDir = path.join(workspaceDir, "ppt_outputs");
const draftDir = path.join(buildDir, "draft");
const finalPath = path.join(outputDir, "KG_nodes_entities_concepts_transitions_v3.pptx");

await fs.mkdir(draftDir, { recursive: true });
await fs.mkdir(outputDir, { recursive: true });

const W = 1280;
const H = 720;
const C = {
  navy: "#102A43",
  blue: "#2F80ED",
  teal: "#0E8A8A",
  green: "#2E9D68",
  orange: "#D97706",
  red: "#C2413A",
  purple: "#7654A8",
  ink: "#1F2933",
  muted: "#52606D",
  bg: "#F7FAFC",
  white: "#FFFFFF",
  line: "#CBD5E1",
  paleBlue: "#EAF3FF",
  paleTeal: "#E7F7F6",
  paleGreen: "#EAF7EF",
  paleOrange: "#FFF4E5",
  palePurple: "#F1ECFA",
  paleRed: "#FDECEC",
};

function addText(slide, text, x, y, w, h, size = 22, color = C.ink, bold = false, align = "left") {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position: { left: x, top: y, width: w, height: h },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.style = { fontSize: `${size}pt`, color, bold, fontFamily: "Aptos", align, verticalAlign: "middle" };
  return shape;
}

function addBox(slide, text, x, y, w, h, fill, line = fill, size = 22, color = C.ink, bold = false, radius = "rounded-lg") {
  const shape = slide.shapes.add({
    geometry: "roundRect",
    position: { left: x, top: y, width: w, height: h },
    fill,
    line: { style: "solid", fill: line, width: 1.5 },
    borderRadius: radius,
  });
  shape.text = text;
  shape.text.style = { fontSize: `${size}pt`, color, bold, fontFamily: "Aptos", align: "center", verticalAlign: "middle" };
  return shape;
}

function addCircle(slide, text, x, y, d, fill, size = 20, color = C.white) {
  const shape = slide.shapes.add({
    geometry: "ellipse",
    position: { left: x, top: y, width: d, height: d },
    fill,
    line: { style: "solid", fill, width: 1 },
  });
  shape.text = text;
  shape.text.style = { fontSize: `${size}pt`, color, bold: true, fontFamily: "Aptos", align: "center", verticalAlign: "middle" };
  return shape;
}

function addRule(slide, x, y, w, color = C.line) {
  slide.shapes.add({
    geometry: "line",
    position: { left: x, top: y, width: w, height: 0 },
    line: { style: "solid", fill: color, width: 2 },
  });
}

function header(slide, title, subtitle = "") {
  slide.background.fill = C.bg;
  addText(slide, title, 64, 38, 1150, 56, 31, C.navy, true);
  if (subtitle) addText(slide, subtitle, 66, 94, 1120, 36, 16, C.muted, false);
  addRule(slide, 64, 135, 1152, C.blue);
}

function footer(slide, n) {
  addText(slide, "Land–Atmosphere Knowledge Graph", 64, 684, 500, 20, 11, C.muted);
  addText(slide, String(n), 1180, 684, 36, 20, 11, C.muted, false, "right");
}

function note(slide, text) {
  slide.speakerNotes.text = text;
}

const presentation = Presentation.create({ slideSize: { width: W, height: H } });

// Slide 1
{
  const s = presentation.slides.add();
  s.background.fill = C.navy;
  addText(s, "Understanding the Knowledge Graph", 76, 112, 850, 80, 42, C.white, true);
  addText(s, "Nodes, entities, concepts, claims, contexts, and transitions", 80, 208, 920, 58, 25, "#D9EAF7");
  addText(s, "CWA and BSH land-atmosphere example", 82, 292, 600, 40, 18, "#9CC7E8");
  addCircle(s, "forest\ncover", 890, 155, 120, C.green, 18);
  addCircle(s, "rainfall", 1038, 328, 120, C.blue, 18);
  addCircle(s, "air\ntemperature", 840, 480, 120, C.orange, 16);
  addText(s, "The purpose of this deck is to make the graph vocabulary easy to explain.", 82, 520, 700, 54, 20, C.white);
  note(s, "Opening slide. The deck explains the graph vocabulary in simple language and uses a land-atmosphere example.");
}

// Slide 2
{
  const s = presentation.slides.add();
  header(s, "Node, entity, and concept", "They are related, but they are not exactly the same word");
  addBox(s, "NODE\nThe object stored in the graph", 75, 190, 320, 150, C.paleBlue, C.blue, 24, C.navy, true);
  addBox(s, "ENTITY\nThe real thing or scientific item represented", 480, 190, 320, 150, C.paleGreen, C.green, 22, C.navy, true);
  addBox(s, "CONCEPT\nA general scientific idea or category", 885, 190, 320, 150, C.paleOrange, C.orange, 22, C.navy, true);
  addText(s, "Example: the KG stores a node whose label is “forest cover decrease”.", 90, 390, 1080, 38, 22, C.ink, true, "center");
  addText(s, "The node is the graph object. The entity is the scientific thing being discussed. The concept is the general idea behind it.", 150, 445, 980, 62, 20, C.muted, false, "center");
  addBox(s, "In this project, concepts are usually represented by State nodes.\nA State combines a concept with a condition or direction.", 270, 555, 740, 70, C.palePurple, C.purple, 18, C.navy, true);
  footer(s, 2);
  note(s, "Key explanation: node is a graph term, entity is the represented item, and concept is the general scientific idea. In this KG, State nodes usually store concept plus direction, such as forest cover decrease.");
}

// Slide 3
{
  const s = presentation.slides.add();
  header(s, "A concept becomes a State when its condition is included", "This is the level used for mechanism connections");
  addText(s, "Concept", 165, 170, 190, 32, 18, C.muted, true, "center");
  addText(s, "Condition", 545, 170, 190, 32, 18, C.muted, true, "center");
  addText(s, "State node used in the KG", 895, 170, 260, 32, 18, C.muted, true, "center");
  addCircle(s, "Forest\ncover", 160, 250, 170, C.green, 24);
  addText(s, "+", 395, 302, 80, 46, 34, C.navy, true, "center");
  addCircle(s, "decrease", 540, 250, 170, C.orange, 22);
  addText(s, "=", 775, 302, 80, 46, 34, C.navy, true, "center");
  addBox(s, "Forest cover\ndecrease", 895, 250, 260, 170, C.paleGreen, C.green, 25, C.navy, true);
  addText(s, "The graph connects States because the paper usually reports a direction or condition, not only a general topic.", 155, 480, 970, 56, 22, C.ink, false, "center");
  addBox(s, "Examples\nEvapotranspiration decrease\nRainfall increase\nSoil moisture low", 370, 560, 540, 76, C.paleBlue, C.blue, 17, C.navy, false);
  footer(s, 3);
  note(s, "This slide makes the State-node idea concrete. Forest cover is the concept. Decrease is the condition. Together they form the state node forest cover decrease.");
}

// Slide 4
{
  const s = presentation.slides.add();
  header(s, "A Claim connects two State nodes", "The Claim carries the relation and the evidence");
  addCircle(s, "Forest\ncover\ndecrease", 110, 235, 190, C.green, 22);
  addBox(s, "CLAIM\ncausal or associative\n+ paper + context + evidence", 430, 245, 390, 170, C.palePurple, C.purple, 21, C.navy, true);
  addCircle(s, "Evapotranspiration\ndecrease", 950, 235, 190, C.blue, 20);
  addText(s, "FROM", 305, 305, 110, 28, 15, C.muted, true, "center");
  addText(s, "TO", 820, 305, 90, 28, 15, C.muted, true, "center");
  addRule(s, 300, 330, 125, C.line);
  addRule(s, 820, 330, 125, C.line);
  addText(s, "A Claim is not just an arrow. It explains what relation the paper reported and keeps the supporting evidence attached.", 140, 485, 1000, 62, 22, C.ink, false, "center");
  addBox(s, "Example claim\n“Reduced forest cover was associated with reduced evapotranspiration under the study conditions.”", 235, 580, 810, 58, C.paleOrange, C.orange, 17, C.navy, false);
  footer(s, 4);
  note(s, "The Claim is the evidence-bearing relationship. It stores causal or associative type, context, paper, and SourceBlock references.");
}

// Slide 5
{
  const s = presentation.slides.add();
  header(s, "Transition means a change between scenarios", "Transition is different from a scientific Claim");
  addBox(s, "CONTEXT A\nBefore intervention\nDense forest\nHumid summer", 100, 230, 310, 185, C.paleGreen, C.green, 22, C.navy, true);
  addBox(s, "TRANSITION\nDeforestation intervention\nControl → changed land cover", 485, 235, 310, 175, C.paleOrange, C.orange, 18, C.navy, true);
  addBox(s, "CONTEXT B\nAfter intervention\nReduced forest cover\nChanged surface", 870, 230, 310, 185, C.paleRed, C.red, 22, C.navy, true);
  addText(s, "scenario changes", 410, 300, 80, 28, 13, C.muted, false, "center");
  addText(s, "scenario changes", 795, 300, 80, 28, 13, C.muted, false, "center");
  addText(s, "Transition = what changed in the study setup", 270, 485, 740, 44, 25, C.navy, true, "center");
  addText(s, "Claim = what scientific relationship was reported after or during that change", 180, 545, 920, 42, 21, C.muted, false, "center");
  addBox(s, "Example: Control forest → deforestation scenario", 350, 610, 580, 45, C.paleBlue, C.blue, 17, C.navy, true);
  footer(s, 5);
  note(s, "Transition describes a before-and-after scenario or context change. It is not the same as a relation between two concepts. A paper may contain multiple claims within one transition.");
}

// Slide 6
{
  const s = presentation.slides.add();
  header(s, "One complete land-atmosphere example", "The same paper can provide contexts, a transition, claims, and evidence");
  addBox(s, "CONTEXT A\nDense forest\nHumid summer\nNormal soil moisture", 75, 185, 240, 165, C.paleGreen, C.green, 19, C.navy, true);
  addBox(s, "TRANSITION\nDeforestation", 370, 225, 190, 90, C.paleOrange, C.orange, 20, C.navy, true);
  addBox(s, "CONTEXT B\nReduced forest cover\nDrier surface", 615, 185, 240, 165, C.paleRed, C.red, 19, C.navy, true);
  addBox(s, "CLAIM PATH\nForest cover decrease\n→ ET decrease\n→ atmospheric moisture decrease\n→ rainfall response", 910, 175, 285, 185, C.palePurple, C.purple, 18, C.navy, true);
  addText(s, "Each claim keeps its context and SourceBlock evidence.", 250, 430, 780, 40, 24, C.navy, true, "center");
  addBox(s, "Paper\n  ↓\nSourceBlock: exact paragraph, table, or figure caption", 400, 505, 480, 125, C.paleBlue, C.blue, 17, C.navy, true);
  addText(s, "This is how the graph stays auditable.", 370, 650, 540, 28, 18, C.muted, false, "center");
  footer(s, 6);
  note(s, "This slide combines the vocabulary in one example. The transition is the scenario change. The claim path contains scientific relationships. SourceBlocks preserve the exact supporting evidence.");
}

// Slide 7
{
  const s = presentation.slides.add();
  header(s, "How to explain the KG in one sentence", "Use this wording when presenting the project");
  addBox(s, "NODE", 90, 190, 190, 70, C.paleBlue, C.blue, 25, C.navy, true);
  addText(s, "is the graph object", 300, 202, 230, 44, 22, C.ink);
  addBox(s, "ENTITY", 90, 300, 190, 70, C.paleGreen, C.green, 25, C.navy, true);
  addText(s, "is the scientific item represented", 300, 312, 390, 44, 22, C.ink);
  addBox(s, "CONCEPT / STATE", 90, 410, 250, 70, C.paleOrange, C.orange, 22, C.navy, true);
  addText(s, "is the idea plus its condition, such as rainfall increase", 370, 422, 600, 44, 22, C.ink);
  addBox(s, "CLAIM", 90, 520, 190, 70, C.palePurple, C.purple, 25, C.navy, true);
  addText(s, "connects two States and stores the relation and evidence", 300, 532, 720, 44, 22, C.ink);
  addBox(s, "TRANSITION", 780, 225, 340, 130, C.paleRed, C.red, 25, C.navy, true);
  addText(s, "describes a before-and-after scenario change", 800, 390, 310, 80, 21, C.ink, false, "center");
  addBox(s, "CONTEXT", 780, 520, 340, 100, C.paleTeal, C.teal, 25, C.navy, true);
  addText(s, "describes where and under what conditions the claim applies", 800, 635, 310, 36, 17, C.muted, false, "center");
  footer(s, 7);
  note(s, "Suggested final explanation: A node is the graph object, an entity is the scientific item represented, a concept/state is the idea plus its condition, a claim connects states, a transition describes a scenario change, and context says where and when the claim applies.");
}

// Slide 8
{
  const s = presentation.slides.add();
  header(s, "What the interactive KG should show", "Clicking a node or claim should reveal the meaning behind the graph");
  addBox(s, "Click a node", 90, 195, 260, 90, C.paleBlue, C.blue, 23, C.navy, true);
  addText(s, "Show label, type, concept, state, degree, connected claims", 390, 210, 390, 60, 17, C.ink);
  addBox(s, "Click a claim", 90, 335, 260, 90, C.palePurple, C.purple, 23, C.navy, true);
  addText(s, "Show relation type, source state, target state, context, paper, evidence", 390, 350, 400, 60, 17, C.ink);
  addBox(s, "Click a context", 90, 475, 260, 90, C.paleGreen, C.green, 23, C.navy, true);
  addText(s, "Show region, season, environmental facets, transitions, and papers", 390, 490, 400, 60, 17, C.ink);
  addBox(s, "Main judgment\n\nThe graph shape shows structure.\nThe evidence panel shows meaning.\nThe metrics show quality.\nThe expert review checks science.", 840, 240, 320, 330, C.paleOrange, C.orange, 19, C.navy, true);
  footer(s, 8);
  note(s, "Closing slide. The visual graph is only one part of evaluation. The user should inspect node/claim/context details and evidence, then use deterministic metrics and expert review.");
}

const candidatePath = path.join(draftDir, "candidate.pptx");
const pptx = await PresentationFile.exportPptx(presentation);
await pptx.save(candidatePath);

for (const [i, slide] of presentation.slides.items.entries()) {
  const png = await presentation.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(draftDir, `slide-${String(i + 1).padStart(2, "0")}.png`), new Uint8Array(await png.arrayBuffer()));
}

const { finalizePresentation } = await import(pathToFileURL(path.join(skillDir, "container_tools", "artifact_tool_utils.mjs")).href);
const result = await finalizePresentation({
  workspaceDir,
  candidatePath,
  finalPath,
  pythonExecutable: "C:\\Users\\DELL\\AppData\\Local\\Programs\\Python\\Python313\\python.exe",
  integrityValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-heading-fit"],
  requiredNativeTableOwnerSlides: [],
  fontPolicy: { basis: "design", families: ["Aptos"] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(buildDir, "validation_v3.json"),
});
console.log(JSON.stringify({ finalPath, result }, null, 2));
