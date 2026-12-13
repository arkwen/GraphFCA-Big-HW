"""Create a 10-slide GraphFCA presentation.

Run from the repository root:
    pip install -r requirements.txt
    python make_graphfca_presentation.py

Before running this script, execute the final export cell in
notebooks/09_final_evaluation.ipynb. It writes two graph figures from
the actual outer-test patient graph and the prediction-linked Hasse graph.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent
PRESENTATION_DIR = ROOT / "report and presentation"
ASSET_DIR = PRESENTATION_DIR / "assets"
OUTPUT = PRESENTATION_DIR / "GraphFCA_Presentation.pptx"

PATIENT_GRAPH = ASSET_DIR / "patient_knn_local.png"
CONCEPT_GRAPH = ASSET_DIR / "concept_hasse_fragment.png"

# A restrained colour palette on a white background.
INK = "17212B"
MUTED = "596672"
NAVY = "284B63"
BLUE = "4C78A8"
TEAL = "2A9D8F"
ORANGE = "E9A23B"
CORAL = "E76F51"
PALE_BLUE = "EAF1F6"
PALE_TEAL = "E8F4F1"
PALE_ORANGE = "FBF2E3"
PALE_GREY = "F2F4F6"
WHITE = "FFFFFF"
BORDER = "D9E0E5"
FONT = "Montserrat"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": [FONT, "Arial", "DejaVu Sans"],
    "mathtext.fontset": "dejavusans",
})


def color(hex_value):
    return RGBColor.from_string(hex_value)


def add_text(
    slide, x, y, w, h, value, size=18, fill=INK, bold=False,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE, margin=0.04,
):
    shape = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = valign
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)

    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.space_before = Pt(0)
    paragraph.space_after = Pt(0)

    run = paragraph.add_run()
    run.text = str(value)
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color(fill)
    return shape


def add_rect(
    slide, x, y, w, h, fill=WHITE, line=None,
    rounded=True, line_width=1.0,
):
    shape_type = (
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    )
    shape = slide.shapes.add_shape(
        shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    if line:
        shape.line.color.rgb = color(line)
        shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    return shape


def add_arrow(slide, x, y, w, h=0.32, fill=TEAL):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.fill.background()
    return shape


def add_picture_fit(slide, path, x, y, w, h):
    path = Path(path)
    with Image.open(path) as image:
        image_w, image_h = image.size
    scale = min(w / image_w, h / image_h)
    draw_w, draw_h = image_w * scale, image_h * scale
    slide.shapes.add_picture(
        str(path),
        Inches(x + (w - draw_w) / 2),
        Inches(y + (h - draw_h) / 2),
        width=Inches(draw_w),
        height=Inches(draw_h),
    )


def add_base(prs, title, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(WHITE)
    add_text(slide, 0.58, 0.34, 12.15, 0.62, title, 28, INK, True)
    add_rect(slide, 0.60, 1.06, 1.05, 0.055, TEAL, rounded=False)
    if subtitle:
        add_text(slide, 0.60, 1.17, 12.0, 0.40, subtitle, 14, MUTED)
    return slide


def add_cell(
    slide, x, y, w, h, value, fill=WHITE, text_fill=INK,
    size=14, bold=False, align=PP_ALIGN.CENTER,
):
    add_rect(
        slide, x, y, w, h, fill, line=BORDER,
        rounded=False, line_width=0.65,
    )
    add_text(
        slide, x + 0.055, y + 0.025, w - 0.11, h - 0.05,
        value, size, text_fill, bold, align, margin=0.015,
    )


def add_table(
    slide, x, y, widths, row_h, headers, rows,
    highlight_rows=None, font_size=14,
):
    highlight_rows = set(highlight_rows or [])
    x_positions = [x]
    for width in widths[:-1]:
        x_positions.append(x_positions[-1] + width)

    for xp, width, header in zip(x_positions, widths, headers):
        add_cell(
            slide, xp, y, width, row_h, header,
            fill=NAVY, text_fill=WHITE, size=font_size, bold=True,
        )

    for row_index, row in enumerate(rows):
        row_fill = (
            PALE_ORANGE if row_index in highlight_rows
            else (WHITE if row_index % 2 else PALE_GREY)
        )
        for column_index, (xp, width, value) in enumerate(
            zip(x_positions, widths, row)
        ):
            add_cell(
                slide, xp, y + row_h * (row_index + 1),
                width, row_h, value,
                fill=row_fill, text_fill=INK, size=font_size,
                bold=(row_index in highlight_rows and column_index == 0),
                align=PP_ALIGN.LEFT if column_index == 0 else PP_ALIGN.CENTER,
            )


def add_stat(slide, x, y, w, number, label, accent=BLUE):
    add_text(
        slide, x, y, w, 0.57, number, 28, accent, True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide, x, y + 0.51, w, 0.40, label, 13, MUTED,
        align=PP_ALIGN.CENTER,
    )


def render_formula(filename, latex, fontsize=28):
    """Render a LaTeX-style equation as a clean transparent PNG."""
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    output_path = ASSET_DIR / filename
    figure = plt.figure(figsize=(10, 1.0), facecolor="none")
    figure.text(
        0.5, 0.5, "$" + latex + "$",
        ha="center", va="center", fontsize=fontsize, color="#" + INK,
    )
    figure.savefig(
        output_path, dpi=280, transparent=True,
        bbox_inches="tight", pad_inches=0.07,
    )
    plt.close(figure)
    return output_path


def make_deck():
    missing = [
        path for path in (PATIENT_GRAPH, CONCEPT_GRAPH)
        if not path.exists()
    ]
    if missing:
        missing_list = "\n".join("  " + str(path) for path in missing)
        raise SystemExit(
            "The real graph images are missing:\n"
            + missing_list
            + "\nRun the final graph-export cell in "
              "notebooks/09_final_evaluation.ipynb first."
        )

    formula_membership = render_formula(
        "formula_membership.png",
        r"M_{ic}=\mathbf{1}[\mathrm{intent}(c)\subseteq x_i],"
        r"\qquad "
        r"\widetilde M_{ic}=\frac{M_{ic}}{\sum_{c'}M_{ic'}}",
        fontsize=24,
    )
    formula_pooling = render_formula(
        "formula_pooling.png",
        r"h_i^{(C)}=\sum_c\widetilde M_{ic}z_c",
        fontsize=30,
    )
    formula_margin = render_formula(
        "formula_concept_margin.png",
        r"m_i=w^\top s_i+"
        r"\sum_c\widetilde M_{ic}(w^\top z_c)+b",
        fontsize=29,
    )
    formula_contribution = render_formula(
        "formula_single_contribution.png",
        r"\mathrm{Contribution}(i,c)="
        r"\widetilde M_{ic}(w^\top z_c)",
        fontsize=25,
    )

    presentation = Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)

    # 1. Title
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(WHITE)
    add_rect(slide, 0, 0, 0.18, 7.5, TEAL, rounded=False)
    add_text(
        slide, 0.78, 0.65, 11.8, 0.42,
        "CLASSICAL FORMAL CONCEPT ANALYSIS + GRAPH NEURAL NETWORKS",
        13, TEAL, True,
    )
    add_text(slide, 0.76, 1.24, 11.9, 1.08, "GraphFCA", 48, INK, True)
    add_text(
        slide, 0.80, 2.32, 11.6, 0.70,
        "GraphSAGE with a classical concept lattice",
        25, MUTED,
    )
    add_text(
        slide, 0.80, 3.02, 11.2, 0.40,
        "Cleveland Heart Disease | Binary classification",
        16, INK, True,
    )
    add_picture_fit(slide, PATIENT_GRAPH, 0.75, 3.62, 5.75, 2.75)
    add_picture_fit(slide, CONCEPT_GRAPH, 6.75, 3.62, 5.80, 2.75)
    add_text(
        slide, 0.82, 6.72, 11.5, 0.35,
        "303 records  |  13 original predictors  |  5 formal-context configurations",
        14, MUTED,
    )

    # 2. Two representations
    slide = add_base(presentation, "Two complementary representations of a patient")
    add_rect(slide, 0.72, 1.82, 5.72, 3.05, PALE_BLUE)
    add_text(slide, 1.05, 2.12, 5.0, 0.48,
             "Patient similarity", 22, BLUE, True)
    add_text(
        slide, 1.05, 2.90, 5.0, 1.30,
        "Each record is represented by a binary feature profile. "
        "Cosine k-nearest neighbours connect similar records.",
        19, INK,
    )
    add_rect(slide, 6.88, 1.82, 5.72, 3.05, PALE_TEAL)
    add_text(slide, 7.22, 2.12, 5.0, 0.48,
             "Formal concepts", 22, TEAL, True)
    add_text(
        slide, 7.22, 2.90, 5.0, 1.30,
        "A concept groups records sharing the same set of binary "
        "attributes. Direct order relations form a Hasse graph.",
        19, INK,
    )
    add_text(
        slide, 0.92, 5.45, 11.5, 0.95,
        "Question: does the concept graph add a useful representation "
        "alongside patient similarity?",
        21, INK, True, align=PP_ALIGN.CENTER,
    )

    # 3. Dataset and context variants
    slide = add_base(presentation, "Dataset and formal-context construction")
    add_stat(slide, 0.65, 1.70, 2.2, "303", "records", BLUE)
    add_stat(slide, 2.95, 1.70, 2.2, "13", "predictors", TEAL)
    add_stat(slide, 5.25, 1.70, 2.3, "164 / 139",
             "no disease / disease", ORANGE)
    add_stat(slide, 7.65, 1.70, 2.1, "242 / 61",
             "train / test records", BLUE)
    add_stat(slide, 10.00, 1.70, 2.2, "37",
             "q3 one-hot attributes", TEAL)

    add_table(
        slide, 0.82, 3.05,
        [3.35, 1.95, 2.75, 3.35], 0.48,
        ["Formal context", "Attributes", "Formal concepts", "Hasse edges"],
        [
            ["q3_onehot", "37", "24,306", "116,169"],
            ["q3_cumulative", "35", "18,382", "86,732"],
            ["q4_onehot", "41", "20,996", "95,849"],
            ["q4_cumulative", "39", "15,984", "71,911"],
            ["clinical_reference", "38", "23,505", "111,741"],
        ],
        highlight_rows={0}, font_size=13,
    )
    add_text(
        slide, 0.92, 6.15, 11.5, 0.58,
        "Quantile cutpoints are fitted on the 242 training records only. "
        "The target label is excluded from the formal context.",
        15, MUTED,
    )

    # 4. Selection and delta-stability trade-off
    slide = add_base(presentation, "Selecting 300 concepts from the candidate pool")
    add_stat(slide, 0.80, 1.60, 2.7, "24,306", "formal concepts", BLUE)
    add_stat(slide, 4.05, 1.60, 2.7, "5,068", "candidates", TEAL)
    add_stat(slide, 7.30, 1.60, 2.7, "300", "selected concepts", ORANGE)
    add_text(
        slide, 10.35, 1.74, 2.15, 0.80,
        "Support ≥ 10\nNon-empty intent",
        14, MUTED, True, align=PP_ALIGN.CENTER,
    )
    add_table(
        slide, 0.78, 2.80,
        [2.75, 2.20, 2.20, 2.50, 2.00], 0.49,
        ["Ranking", "Median intent", "Median support",
         "Isolated nodes", "Selected edges"],
        [
            ["Support", "2", "44", "1", "662"],
            ["Delta-stability", "2", "42", "0", "648"],
            ["Separation", "3", "33", "14", "738"],
            ["Log-lift", "6", "12", "31", "475"],
            ["Purity", "5", "17", "18", "480"],
        ],
        highlight_rows={1}, font_size=13,
    )
    add_text(
        slide, 0.90, 5.95, 11.55, 0.82,
        "Delta-stability favours short, general concepts "
        "(median intent size: 2 attributes). In the unpruned selected "
        "subgraph, it retained 648 Hasse edges and no isolated nodes.",
        16, INK, True,
    )
    add_text(
        slide, 0.90, 6.72, 11.55, 0.30,
        "Ranking uses structural measures; class labels are not used for selection.",
        12, MUTED,
    )

    # 5. Actual patient and concept graphs
    slide = add_base(
        presentation,
        "The graphs are extracted from the actual data",
        "No simulated nodes or hand-drawn example edges.",
    )
    add_text(slide, 0.68, 1.66, 5.9, 0.38,
             "Patient graph | k = 3", 18, BLUE, True,
             align=PP_ALIGN.CENTER)
    add_text(slide, 6.82, 1.66, 5.8, 0.38,
             "Concept Hasse graph | β = 0.01", 18, TEAL, True,
             align=PP_ALIGN.CENTER)
    add_picture_fit(slide, PATIENT_GRAPH, 0.65, 2.02, 5.95, 3.90)
    add_picture_fit(slide, CONCEPT_GRAPH, 6.78, 2.02, 5.95, 3.90)
    add_text(
        slide, 0.82, 6.05, 5.60, 0.54,
        "One held-out patient and its three nearest training records.",
        13, MUTED, align=PP_ALIGN.CENTER,
    )
    add_text(
        slide, 6.95, 6.05, 5.60, 0.54,
        "Prediction-linked fragment: 16 concepts and 19 retained edges.",
        13, MUTED, align=PP_ALIGN.CENTER,
    )
    add_text(
        slide, 0.95, 6.67, 11.4, 0.31,
        "Final concept graph: 648 selected cover edges before pruning, 448 after pruning.",
        12, MUTED, align=PP_ALIGN.CENTER,
    )

    # 6. Results with mean and standard deviation
    slide = add_base(
        presentation,
        "Test results: mean ± SD over five initialisations",
        "Outer test set: 61 records. Classical baselines are single fits.",
    )
    add_table(
        slide, 0.98, 2.00,
        [4.0, 3.45, 3.45], 0.61,
        ["Model", "Balanced accuracy", "ROC-AUC"],
        [
            ["kNN (single fit)", "0.886", "0.937"],
            ["MLP", "0.857 ± 0.012", "0.947 ± 0.002"],
            ["GraphSAGE", "0.863 ± 0.011", "0.937 ± 0.003"],
            ["Concept-only", "0.858 ± 0.019", "0.936 ± 0.003"],
            ["CLSAGE-add", "0.860 ± 0.020", "0.938 ± 0.003"],
            ["CLSAGE-concat", "0.861 ± 0.016", "0.943 ± 0.004"],
        ],
        highlight_rows={2, 5}, font_size=15,
    )
    add_text(
        slide, 1.02, 6.48, 11.2, 0.56,
        "kNN has the highest balanced accuracy. MLP has the highest ROC-AUC. "
        "CLSAGE-concat improves ROC-AUC slightly over GraphSAGE, but not balanced accuracy.",
        15, INK, True, align=PP_ALIGN.CENTER,
    )

    # 7. Model architecture and normalised object-concept weights
    slide = add_base(presentation, "A shared GraphSAGE encoder processes both graphs")
    # Patient branch
    add_rect(slide, 0.60, 1.76, 2.12, 0.90, PALE_BLUE)
    add_text(slide, 0.74, 1.89, 1.84, 0.62,
             "Patient\nfeatures", 17, BLUE, True, align=PP_ALIGN.CENTER)
    add_arrow(slide, 2.78, 2.06, 0.38, fill=BLUE)
    add_rect(slide, 3.23, 1.76, 2.02, 0.90, PALE_BLUE)
    add_text(slide, 3.36, 1.89, 1.76, 0.62,
             "Cosine kNN\ngraph", 16, BLUE, True, align=PP_ALIGN.CENTER)
    add_arrow(slide, 5.31, 2.06, 0.38, fill=BLUE)
    add_rect(slide, 5.77, 1.76, 2.16, 0.90, PALE_BLUE)
    add_text(slide, 5.90, 1.89, 1.90, 0.62,
             "GraphSAGE\n(shared weights)", 15, BLUE, True, align=PP_ALIGN.CENTER)
    add_arrow(slide, 7.99, 2.06, 0.38, fill=BLUE)
    add_rect(slide, 8.45, 1.76, 1.85, 0.90, PALE_BLUE)
    add_text(slide, 8.57, 1.89, 1.61, 0.62,
             "Patient\nembedding", 15, BLUE, True, align=PP_ALIGN.CENTER)

    # Concept branch
    add_rect(slide, 0.60, 3.00, 2.12, 0.90, PALE_TEAL)
    add_text(slide, 0.74, 3.13, 1.84, 0.62,
             "Concept\nintents", 17, TEAL, True, align=PP_ALIGN.CENTER)
    add_arrow(slide, 2.78, 3.30, 0.38, fill=TEAL)
    add_rect(slide, 3.23, 3.00, 2.02, 0.90, PALE_TEAL)
    add_text(slide, 3.36, 3.13, 1.76, 0.62,
             "Weighted\nHasse graph", 16, TEAL, True, align=PP_ALIGN.CENTER)
    add_arrow(slide, 5.31, 3.30, 0.38, fill=TEAL)
    add_rect(slide, 5.77, 3.00, 2.16, 0.90, PALE_TEAL)
    add_text(slide, 5.90, 3.13, 1.90, 0.62,
             "GraphSAGE\n(shared weights)", 15, TEAL, True, align=PP_ALIGN.CENTER)
    add_arrow(slide, 7.99, 3.30, 0.38, fill=TEAL)
    add_rect(slide, 8.45, 3.00, 1.85, 0.90, PALE_TEAL)
    add_text(slide, 8.57, 3.13, 1.61, 0.62,
             "Concept\nembeddings", 15, TEAL, True, align=PP_ALIGN.CENTER)

    add_rect(slide, 10.63, 2.27, 2.08, 1.15, PALE_ORANGE)
    add_text(slide, 10.77, 2.46, 1.80, 0.76,
             "ADD / CONCAT\nClassifier", 16, CORAL, True,
             align=PP_ALIGN.CENTER)
    add_arrow(slide, 10.32, 2.03, 0.25, fill=CORAL)
    add_arrow(slide, 10.32, 3.28, 0.25, fill=CORAL)

    add_picture_fit(slide, formula_membership, 0.85, 4.42, 11.6, 0.70)
    add_picture_fit(slide, formula_pooling, 2.15, 5.36, 9.0, 0.62)
    add_text(
        slide, 0.90, 6.25, 11.5, 0.47,
        "M is the binary membership indicator. Tilde M is its row-normalised form "
        "and is used for concept pooling and the prediction formula.",
        14, MUTED, align=PP_ALIGN.CENTER,
    )

    # 8. Sensitivity and feature ablation
    slide = add_base(
        presentation,
        "Sensitivity checks show small changes",
        "Exploratory results on the 49-record inner validation set.",
    )
    add_text(slide, 0.82, 1.75, 5.6, 0.40,
             "Concept-graph edge density", 18, TEAL, True)
    add_table(
        slide, 0.82, 2.28, [1.75, 2.0, 2.0], 0.56,
        ["β", "Retained edges", "ROC-AUC"],
        [
            ["0.005", "224 / 646", "0.906"],
            ["0.010", "448 / 646", "0.907"],
            ["0.015", "646 / 646", "0.907"],
        ],
        highlight_rows={1}, font_size=14,
    )
    add_text(slide, 6.86, 1.75, 5.4, 0.40,
             "Patient-graph neighbourhood", 18, BLUE, True)
    add_table(
        slide, 6.86, 2.28, [1.65, 2.0, 2.0], 0.56,
        ["k", "Balanced acc.", "F1"],
        [
            ["3", "0.833", "0.815"],
            ["5", "0.798", "0.778"],
            ["10", "0.781", "0.758"],
        ],
        highlight_rows={0}, font_size=14,
    )
    add_text(
        slide, 0.92, 5.12, 11.5, 0.98,
        "Removing ca and thal changed validation results in different directions "
        "across MLP, GraphSAGE and CLSAGE-add. The ablation does not establish "
        "whether these variables are available at the intended prediction time.",
        16, INK, align=PP_ALIGN.CENTER,
    )

    # 9. Interpretation and limits
    slide = add_base(presentation, "Interpretation and limitations")
    add_rect(slide, 0.72, 1.72, 5.76, 3.92, PALE_BLUE)
    add_text(slide, 1.02, 2.02, 5.1, 0.48,
             "Observed on the test set", 20, BLUE, True)
    add_text(
        slide, 1.02, 2.72, 5.05, 2.22,
        "• kNN: highest balanced accuracy (0.886) and F1 (0.877).\n"
        "• MLP: highest ROC-AUC (0.947) and average precision (0.943).\n"
        "• CLSAGE-concat: ROC-AUC 0.943 versus 0.937 for GraphSAGE.",
        16, INK,
    )
    add_rect(slide, 6.84, 1.72, 5.76, 3.92, PALE_ORANGE)
    add_text(slide, 7.14, 2.02, 5.1, 0.48,
             "Not established", 20, CORAL, True)
    add_text(
        slide, 7.14, 2.72, 5.05, 2.25,
        "• No robust predictive advantage across metrics.\n"
        "• Small validation (49) and test (61) partitions.\n"
        "• Validation was reused for early stopping and metric reporting.\n"
        "• No external cohort, calibration or clinical-utility analysis.",
        15, INK,
    )
    add_text(
        slide, 0.95, 6.05, 11.45, 0.64,
        "The main result is an inspectable concept-based representation, "
        "not a demonstrated improvement in clinical prediction.",
        18, INK, True, align=PP_ALIGN.CENTER,
    )

    # 10. Concept contribution formula
    slide = add_base(
        presentation,
        "Concept-level contribution to the prediction",
    )
    add_picture_fit(slide, CONCEPT_GRAPH, 0.62, 1.72, 6.10, 4.35)
    add_picture_fit(slide, formula_margin, 6.78, 2.05, 5.95, 0.78)
    add_picture_fit(slide, formula_contribution, 6.88, 3.20, 5.82, 0.70)
    add_picture_fit(slide, formula_membership, 6.95, 4.20, 5.70, 0.70)
    add_text(
        slide, 7.00, 5.18, 5.45, 0.88,
        "Here, tilde M is the row-normalised membership weight defined "
        "on Slide 7. Each term measures one active concept embedding's "
        "contribution to the classifier logit margin.",
        15, INK,
    )
    add_text(
        slide, 0.92, 6.42, 11.6, 0.44,
        "This is a model-specific decomposition, not a causal explanation.",
        14, CORAL, True, align=PP_ALIGN.CENTER,
    )

    PRESENTATION_DIR.mkdir(parents=True, exist_ok=True)
    presentation.save(OUTPUT)
    print("Created:", OUTPUT)
    print("Slides:", len(presentation.slides))
    print("Graph inputs:", PATIENT_GRAPH.name, "and", CONCEPT_GRAPH.name)


if __name__ == "__main__":
    make_deck()
