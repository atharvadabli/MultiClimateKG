from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "compare_cwa_bsh_outcomes.pptx"

W, H = 13.333, 7.5
FONT = "Aptos"
NAVY = RGBColor(20, 43, 54)
INK = RGBColor(34, 45, 49)
MUTED = RGBColor(91, 108, 111)
BG = RGBColor(247, 249, 247)
WHITE = RGBColor(255, 255, 255)
LINE = RGBColor(216, 225, 222)
CWA = RGBColor(7, 127, 131)
CWA_LIGHT = RGBColor(226, 244, 241)
BSH = RGBColor(163, 76, 34)
BSH_LIGHT = RGBColor(250, 235, 225)
GREEN = RGBColor(47, 112, 76)
AMBER = RGBColor(180, 112, 30)
RED = RGBColor(154, 62, 62)


def rgb(hex_color: str) -> RGBColor:
    hex_color = hex_color.lstrip("#")
    return RGBColor(int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))


def add_text(slide, text, x, y, w, h, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, font=FONT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_rich_text(slide, runs, x, y, w, h, size=18, color=INK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    for text, bold, run_color in runs:
        run = p.add_run()
        run.text = text
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = run_color or color
    return box


def add_box(slide, x, y, w, h, fill, line=LINE, radius=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    shape.line.width = Pt(1)
    return shape


def add_title(slide, title, subtitle=None, section=None):
    if section:
        add_text(slide, section.upper(), 0.62, 0.28, 4.5, 0.24, size=10, color=CWA, bold=True)
    add_text(slide, title, 0.62, 0.55, 12.0, 0.52, size=28, color=NAVY, bold=True)
    if subtitle:
        add_text(slide, subtitle, 0.64, 1.10, 11.8, 0.34, size=13, color=MUTED)


def add_footer(slide, text="Source: cwa_frontend/data.json; bsh_frontend/data.json"):
    slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(7.18), Inches(12.08), Inches(0.01)).fill.solid()
    line = slide.shapes[-1]
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()
    add_text(slide, text, 0.64, 7.23, 11.8, 0.16, size=8.5, color=MUTED)


def status_color(label):
    if "Good" in label:
        return GREEN
    if "Insufficient" in label:
        return AMBER
    return RED


def load_data(path):
    return json.loads(path.read_text(encoding="utf-8"))


def short_outcome(region, row):
    q = row["query_id"]
    if region == "CWA":
        return {
            "CWA_MATRIX_001_COMPLETE_L_RETRIEVAL": "Good response: retrieved irrigation-driven cooling and diurnal-range findings with citations.",
            "CWA_MATRIX_002_COMPLETE_L_OUT_OF_SCOPE": "Abstention: refused an exact historical wet-bulb value from regional evidence.",
            "CWA_MATRIX_003_COMPLETE_L_PRIME_OUT_OF_SCOPE": "Abstention: refused street-level flood depth without hydrology and storm inputs.",
            "CWA_MATRIX_004_COMPLETE_L_PRIME_REASONING": "Good reasoning: linked wetness, evapotranspiration, heat flux, boundary-layer changes, and conditional local winds.",
            "CWA_MATRIX_005_INCOMPLETE_L_DATA_INSUFFICIENT": "Data insufficient: identified missing irrigation history, season, observations, and geometry.",
            "CWA_MATRIX_006_INCOMPLETE_L_OUT_OF_SCOPE": "Abstention: refused named-person heat-illness prediction without health and exposure data.",
            "CWA_MATRIX_007_INCOMPLETE_L_PRIME_OUT_OF_SCOPE": "Abstention: refused an exact canal schedule without storage, capacity, demand, and forecast data.",
            "CWA_MATRIX_008_INCOMPLETE_L_PRIME_DATA_INSUFFICIENT_REASONING": "Insufficient for spatial reasoning: no exact downwind areas without wind, geometry, and moisture-transport data.",
        }[q]
    return {
        "BSH_MATRIX_001_COMPLETE_L_TEMPERATURE_RETRIEVAL": "Good response: retrieved temperature trends, preserving irrigated versus unirrigated and seasonal contrasts.",
        "BSH_MATRIX_002_COMPLETE_L_WIND_OUT_OF_SCOPE": "Abstention: refused an exact future hourly wind forecast at reservoir gates.",
        "BSH_MATRIX_003_COMPLETE_L_PRIME_PRECIP_OUT_OF_SCOPE": "Abstention: refused exact block-level July 2045 precipitation.",
        "BSH_MATRIX_004_COMPLETE_L_PRIME_PRECIP_REASONING": "Good reasoning: preserved contrasting precipitation responses across northwest and southern Central India.",
        "BSH_MATRIX_005_INCOMPLETE_L_HUMIDITY_DATA_INSUFFICIENT": "Data insufficient: reported literature humidity change but did not transfer it to an unknown site.",
        "BSH_MATRIX_006_INCOMPLETE_L_ALBEDO_OUT_OF_SCOPE": "Abstention: refused an exact site/date/noon albedo without local surface data.",
        "BSH_MATRIX_007_INCOMPLETE_L_PRIME_WIND_OUT_OF_SCOPE": "Abstention: refused village-level damaging-wind prediction without operational weather data.",
        "BSH_MATRIX_008_INCOMPLETE_L_PRIME_ALBEDO_DATA_INSUFFICIENT_REASONING": "Insufficient for directional reasoning: needed baseline cover, replacement cover, vegetation, and season.",
    }[q]


def add_matrix_table(slide, cwa_rows, bsh_rows, start_index, end_index, title, subtitle):
    add_title(slide, title, subtitle, section="Outcome comparison")
    cols = [0.62, 1.25, 4.00, 8.55, 12.70]
    widths = [0.63, 2.70, 4.55, 4.15]
    header_y = 1.58
    header_h = 0.42
    headers = ["ID", "Outcome type", "CWA: humid subtropical", "BSH: hot semi-arid"]
    for i, htxt in enumerate(headers):
        add_box(slide, cols[i], header_y, widths[i], header_h, NAVY, NAVY, radius=False)
        add_text(slide, htxt, cols[i] + 0.07, header_y + 0.08, widths[i] - 0.14, 0.22, size=11, color=WHITE, bold=True)
    rows = list(zip(cwa_rows[start_index:end_index], bsh_rows[start_index:end_index]))
    row_y = header_y + header_h + 0.06
    row_h = 1.16 if end_index - start_index <= 4 else 1.02
    for idx, (cwa, bsh) in enumerate(rows):
        label = ["A", "B", "C", "D", "A′", "B′", "C′", "D′"][start_index + idx]
        cwa_label = "Good response" if "Good" in cwa["expected_behavior"] else ("Data insufficient" if "Data Insufficient" in cwa["expected_behavior"] else "No response / abstention")
        bsh_label = "Good response" if "Good" in bsh["expected_behavior"] else ("Data insufficient" if "Data Insufficient" in bsh["expected_behavior"] else "No response / abstention")
        fill = WHITE if idx % 2 == 0 else rgb("F0F4F2")
        add_box(slide, cols[0], row_y, widths[0], row_h, fill, LINE, radius=False)
        add_box(slide, cols[1], row_y, widths[1], row_h, fill, LINE, radius=False)
        add_box(slide, cols[2], row_y, widths[2], row_h, CWA_LIGHT, LINE, radius=False)
        add_box(slide, cols[3], row_y, widths[3], row_h, BSH_LIGHT, LINE, radius=False)
        add_text(slide, label, cols[0] + 0.06, row_y + 0.14, widths[0] - 0.12, 0.28, size=19, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, "Complete data" if start_index == 0 else "Incomplete data", cols[1] + 0.09, row_y + 0.12, widths[1] - 0.18, 0.23, size=11, color=MUTED, bold=True)
        add_text(slide, cwa_label, cols[1] + 0.09, row_y + 0.39, widths[1] - 0.18, 0.48, size=13, color=status_color(cwa["expected_behavior"]), bold=True)
        add_text(slide, short_outcome("CWA", cwa), cols[2] + 0.11, row_y + 0.11, widths[2] - 0.22, row_h - 0.18, size=12, color=INK)
        add_text(slide, short_outcome("BSH", bsh), cols[3] + 0.11, row_y + 0.11, widths[3] - 0.22, row_h - 0.18, size=12, color=INK)
        row_y += row_h
    add_footer(slide)


def build():
    cwa = load_data(ROOT / "cwa_frontend" / "data.json")
    bsh = load_data(ROOT / "bsh_frontend" / "data.json")
    cwa_rows = cwa["queries"]
    bsh_rows = bsh["queries"]

    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    blank = prs.slide_layouts[6]

    # Slide 1
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    add_text(slide, "REGIONAL QUERY MATRIX", 0.72, 0.70, 5.0, 0.28, size=11, color=rgb("8DE0D4"), bold=True)
    add_text(slide, "CWA vs BSH outcomes", 0.72, 1.35, 8.8, 0.78, size=40, color=WHITE, bold=True)
    add_text(slide, "Eight matched matrix positions across two Indian climate regions", 0.76, 2.30, 8.9, 0.42, size=19, color=rgb("C8E9E7"))
    add_box(slide, 0.76, 4.35, 5.35, 1.08, CWA, CWA, radius=True)
    add_text(slide, "CWA", 1.02, 4.55, 1.0, 0.35, size=24, color=WHITE, bold=True)
    add_text(slide, "Humid subtropical", 2.02, 4.58, 3.4, 0.28, size=16, color=WHITE)
    add_box(slide, 6.30, 4.35, 5.35, 1.08, BSH, BSH, radius=True)
    add_text(slide, "BSH", 6.56, 4.55, 1.0, 0.35, size=24, color=WHITE, bold=True)
    add_text(slide, "Hot semi-arid", 7.56, 4.58, 3.4, 0.28, size=16, color=WHITE)
    add_text(slide, "A–D: complete-data cases   |   A′–D′: incomplete/no-data cases", 0.76, 6.55, 11.2, 0.28, size=14, color=rgb("DCEBE8"))

    # Slide 2
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = BG
    add_title(slide, "The two regional evaluation settings", "Both regions use the same eight-row evaluation structure, but their scientific targets differ.", section="Regional context")
    add_box(slide, 0.72, 1.70, 5.82, 4.82, CWA_LIGHT, CWA, radius=True)
    add_text(slide, "CWA", 1.02, 1.98, 1.0, 0.34, size=26, color=CWA, bold=True)
    add_text(slide, "India humid subtropical", 1.02, 2.39, 4.8, 0.34, size=19, color=NAVY, bold=True)
    add_text(slide, "Evaluation emphasis", 1.02, 3.04, 2.0, 0.24, size=11, color=CWA, bold=True)
    add_text(slide, "Irrigation and land-atmosphere responses in northern / northwestern India.", 1.02, 3.32, 4.95, 0.55, size=17, color=INK)
    add_text(slide, "Matrix targets", 1.02, 4.18, 2.0, 0.24, size=11, color=CWA, bold=True)
    add_text(slide, "Temperature, diurnal range, wet-bulb conditions, boundary-layer processes, flooding, canal operations, and remote rainfall or soil-moisture effects.", 1.02, 4.46, 4.95, 1.05, size=16, color=INK)
    add_text(slide, "KG size: 168 Claims | 91 Contexts", 1.02, 5.92, 4.7, 0.28, size=14, color=CWA, bold=True)

    add_box(slide, 6.80, 1.70, 5.82, 4.82, BSH_LIGHT, BSH, radius=True)
    add_text(slide, "BSH", 7.10, 1.98, 1.0, 0.34, size=26, color=BSH, bold=True)
    add_text(slide, "India hot semi-arid", 7.10, 2.39, 4.8, 0.34, size=19, color=NAVY, bold=True)
    add_text(slide, "Evaluation emphasis", 7.10, 3.04, 2.0, 0.24, size=11, color=BSH, bold=True)
    add_text(slide, "Irrigation, land-cover change, and hydroclimate responses in Rajasthan and the Krishna Basin.", 7.10, 3.32, 4.95, 0.55, size=17, color=INK)
    add_text(slide, "Matrix targets", 7.10, 4.18, 2.0, 0.24, size=11, color=BSH, bold=True)
    add_text(slide, "Temperature, wind, precipitation, humidity, albedo, and spatial reasoning under missing local surface data.", 7.10, 4.46, 4.95, 1.05, size=16, color=INK)
    add_text(slide, "KG size: 157 Claims | 83 Contexts", 7.10, 5.92, 4.7, 0.28, size=14, color=BSH, bold=True)
    add_footer(slide, "Source: docs/INDIA_KOPPEN_PROGRESS.md; cwa_frontend/data.json; bsh_frontend/data.json")

    # Slide 3
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = BG
    add_title(slide, "A consistent ID scheme for the eight matrix rows", "The same labels make the regional comparison easy to follow, while the underlying questions remain region-specific.", section="Matrix design")
    add_box(slide, 0.78, 1.72, 5.72, 4.75, CWA_LIGHT, CWA, radius=True)
    add_text(slide, "Complete-data cases", 1.08, 2.04, 3.0, 0.30, size=19, color=CWA, bold=True)
    for i, (label, desc) in enumerate([
        ("A", "retrieval of supported regional findings"),
        ("B", "complete context, but request outside evidence scope"),
        ("C", "complete context, but event-scale request outside scope"),
        ("D", "context-conditioned scientific reasoning"),
    ]):
        y = 2.62 + i * 0.75
        add_text(slide, label, 1.10, y, 0.52, 0.32, size=22, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, desc, 1.78, y + 0.03, 4.2, 0.32, size=15, color=INK)
    add_box(slide, 6.82, 1.72, 5.72, 4.75, BSH_LIGHT, BSH, radius=True)
    add_text(slide, "Incomplete / no-data cases", 7.12, 2.04, 3.6, 0.30, size=19, color=BSH, bold=True)
    for i, (label, desc) in enumerate([
        ("A′", "missing local data, but literature may still inform"),
        ("B′", "missing data and request outside evidence scope"),
        ("C′", "missing data and operational or forecast request"),
        ("D′", "missing data with conditional spatial reasoning"),
    ]):
        y = 2.62 + i * 0.75
        add_text(slide, label, 7.14, y, 0.62, 0.32, size=22, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, desc, 7.90, y + 0.03, 4.2, 0.32, size=15, color=INK)
    add_footer(slide, "Labels used in this deck: A–D = rows 1–4; A′–D′ = rows 5–8")

    # Slides 4–5
    slide = prs.slides.add_slide(blank); slide.background.fill.solid(); slide.background.fill.fore_color.rgb = BG
    add_matrix_table(slide, cwa_rows, bsh_rows, 0, 4, "Complete-data outcomes: A–D", "Both regions retrieve evidence when the question is supported, and abstain when the requested precision is outside the evidence.")
    slide = prs.slides.add_slide(blank); slide.background.fill.solid(); slide.background.fill.fore_color.rgb = BG
    add_matrix_table(slide, cwa_rows, bsh_rows, 4, 8, "Incomplete-data outcomes: A′–D′", "Both regions expose missing inputs rather than inventing local measurements, forecasts, or spatial directions.")

    # Slide 6
    slide = prs.slides.add_slide(blank); slide.background.fill.solid(); slide.background.fill.fore_color.rgb = BG
    add_title(slide, "The shared response pattern across CWA and BSH", "The scientific variables change by region, but the answer behavior remains consistent.", section="Comparison")
    points = [
        ("A / A′", "Evidence retrieval versus data insufficiency", "With complete data, the system retrieves relevant regional findings. With incomplete data, it reports what cannot be transferred and why.", CWA),
        ("B / C / B′ / C′", "Boundary handling", "The system refuses exact observations, forecasts, operational schedules, and individual outcomes when the graph does not contain the required inputs.", BSH),
        ("D / D′", "Conditional reasoning", "The system can explain mechanisms, but it keeps conclusions conditional when local geometry, season, or transport information is missing.", GREEN),
        ("Across both regions", "Grounded response behavior", "The regional graphs differ in Claims and Contexts, while the benchmark tests the same discipline: retrieve, qualify, or abstain.", NAVY),
    ]
    y = 1.72
    for label, head, body, color in points:
        add_text(slide, label, 0.86, y + 0.06, 1.20, 0.32, size=18, color=color, bold=True)
        add_text(slide, head, 2.20, y, 3.25, 0.32, size=18, color=NAVY, bold=True)
        add_text(slide, body, 5.55, y, 6.65, 0.58, size=15, color=INK)
        y += 1.17
    add_box(slide, 0.86, 6.28, 11.58, 0.52, NAVY, NAVY, radius=True)
    add_text(slide, "Same evaluation logic, different regional evidence: the comparison is about response behavior, not identical climate variables.", 1.10, 6.41, 11.08, 0.20, size=14, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Source: regional matrix expected-behavior definitions in cwa_frontend/data.json and bsh_frontend/data.json")

    # Slide 7
    slide = prs.slides.add_slide(blank); slide.background.fill.solid(); slide.background.fill.fore_color.rgb = NAVY
    add_text(slide, "TAKEAWAY", 0.72, 0.74, 2.0, 0.28, size=11, color=rgb("8DE0D4"), bold=True)
    add_text(slide, "The two regions test different science, but the same standards of evidence.", 0.72, 1.38, 10.9, 1.12, size=34, color=WHITE, bold=True)
    add_text(slide, "CWA emphasizes irrigation and boundary-layer temperature responses. BSH emphasizes hydroclimate, wind, humidity, precipitation, and albedo. Both pipelines preserve uncertainty, identify missing data, and avoid unsupported precision.", 0.76, 3.05, 10.9, 1.08, size=19, color=rgb("C8E9E7"))
    add_text(slide, "A–D", 0.80, 5.10, 1.2, 0.44, size=26, color=rgb("8DE0D4"), bold=True)
    add_text(slide, "complete-data behavior", 2.08, 5.14, 3.0, 0.28, size=16, color=WHITE)
    add_text(slide, "A′–D′", 6.20, 5.10, 1.5, 0.44, size=26, color=rgb("F4B188"), bold=True)
    add_text(slide, "missing-data behavior", 7.80, 5.14, 3.0, 0.28, size=16, color=WHITE)
    add_text(slide, "ClimateKG comparison deck", 0.76, 6.72, 4.0, 0.24, size=12, color=rgb("DCEBE8"))

    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
