"""
generate_report.py -- Generates GigaChad_Team11_Assignment_1_Report.pdf for
AI255TBD Edge AI Module 1: How Long Will the Battery Last? (Team 11: GigaChad).

Uses verified measurements, model config, benchmark logs, and plots from GigaChad-1.
"""
import json
import os

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_PDF = os.path.join(ROOT, "GigaChad_Team11_Assignment_1_Report.pdf")

# Palette matching Team 11's other course reports
NAVY = colors.HexColor("#1B365D")
BLUE = colors.HexColor("#2B6CB0")
LIGHT_BG = colors.HexColor("#F0F4F8")
BORDER = colors.HexColor("#CBD5E0")
ACCENT = colors.HexColor("#2F855A")
WARN_BG = colors.HexColor("#FFFBEB")
DARK_TEXT = colors.HexColor("#1A202C")
MUTED = colors.HexColor("#4A5568")

styles = getSampleStyleSheet()

S_BANNER_SUB = ParagraphStyle(
    "BannerSub", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=8.5, leading=11, textColor=colors.HexColor("#BEE3F8"), spaceAfter=2,
)
S_BANNER_TITLE = ParagraphStyle(
    "BannerTitle", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=17.5, leading=21, textColor=colors.white, spaceAfter=3,
)
S_BANNER_DESC = ParagraphStyle(
    "BannerDesc", parent=styles["Normal"], fontName="Helvetica",
    fontSize=9.2, leading=12.5, textColor=colors.HexColor("#E2E8F0"),
)
S_META = ParagraphStyle(
    "Meta", parent=styles["Normal"], fontName="Helvetica",
    fontSize=8.2, leading=11.5, textColor=colors.HexColor("#EDF2F7"),
)
S_KPI_VAL = ParagraphStyle(
    "KpiVal", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=13.5, leading=16, textColor=NAVY, alignment=1,
)
S_KPI_LBL = ParagraphStyle(
    "KpiLbl", parent=styles["Normal"], fontName="Helvetica",
    fontSize=7.5, leading=10, textColor=MUTED, alignment=1,
)
S_H1 = ParagraphStyle(
    "H1", parent=styles["Heading1"], fontName="Helvetica-Bold",
    fontSize=12.2, leading=15.5, textColor=NAVY, spaceBefore=10, spaceAfter=5,
)
S_H2 = ParagraphStyle(
    "H2", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=9.8, leading=13, textColor=BLUE, spaceBefore=7, spaceAfter=3,
)
S_P = ParagraphStyle(
    "Body", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=8.8, leading=12.8, textColor=DARK_TEXT, spaceAfter=4.5,
)
S_BUL = ParagraphStyle(
    "Bullet", parent=S_P, leftIndent=12, firstLineIndent=-8, spaceAfter=3,
)
S_CAP = ParagraphStyle(
    "Caption", parent=styles["Normal"], fontName="Helvetica-Oblique",
    fontSize=7.8, leading=10.5, textColor=MUTED, alignment=1, spaceBefore=2, spaceAfter=6,
)
S_TH = ParagraphStyle(
    "TH", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=7.9, leading=10.2, textColor=colors.white,
)
S_TD = ParagraphStyle(
    "TD", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=7.9, leading=10.4, textColor=DARK_TEXT,
)
S_TD_B = ParagraphStyle(
    "TDB", parent=S_TD, fontName="Helvetica-Bold",
)


def styled_table(rows, col_widths=None, header_bg=NAVY, bold_last=False):
    wrapped = []
    for r_idx, row in enumerate(rows):
        if r_idx == 0:
            st = S_TH
        elif bold_last and r_idx == len(rows) - 1:
            st = S_TD_B
        else:
            st = S_TD
        wrapped.append([
            Paragraph(str(c), st) if not isinstance(c, Paragraph) else c
            for c in row
        ])
    t = Table(wrapped, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if bold_last:
        cmds.append(("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#EBF4FF")))
    t.setStyle(TableStyle(cmds))
    return t


def callout_box(title, body_html, bg=LIGHT_BG, bar=BLUE):
    content = Paragraph(f"<b>{title}</b><br/>{body_html}", S_P)
    t = Table([[content]], colWidths=[17.4 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, bar),
        ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def fit_image(rel_path, max_w_cm, max_h_cm):
    full = os.path.join(ROOT, rel_path)
    with PILImage.open(full) as im:
        w_px, h_px = im.size
    aspect = w_px / float(h_px)
    w = max_w_cm * cm
    h = w / aspect
    if h > max_h_cm * cm:
        h = max_h_cm * cm
        w = h * aspect
    return Image(full, width=w, height=h)


def add_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(1.8 * cm, 1.35 * cm, A4[0] - 1.8 * cm, 1.35 * cm)
    canvas.setFont("Helvetica", 7.8)
    canvas.setFillColor(MUTED)
    canvas.drawString(1.8 * cm, 0.9 * cm, "AI255TBD Edge AI · Module 1 (Assignment 1) · Team 11 (GigaChad)")
    canvas.drawRightString(A4[0] - 1.8 * cm, 0.9 * cm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf():
    cfg = json.load(open(os.path.join(ROOT, "model", "config.json"), encoding="utf-8"))
    mu = cfg["mu"]
    sd = cfg["sd"]

    doc = SimpleDocTemplate(
        OUT_PDF,
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.8 * cm,
        title="AI255TBD Edge AI - Assignment 1 Report (Team 11: GigaChad)",
        author="Team 11 - GigaChad",
    )
    story = []

    # ---- PAGE 1: HEADER BANNER, KPIs & MISSION 1 ----
    banner_left = [
        Paragraph("AI255TBD EDGE AI · MODULE 1 LAB REPORT", S_BANNER_SUB),
        Paragraph("How Long Will the Battery Last?", S_BANNER_TITLE),
        Paragraph("Neural Networks from Scratch to FastAPI Deployment &amp; ESP32-S3 Edge Feasibility", S_BANNER_DESC),
    ]
    banner_meta = [
        Paragraph(
            "<b>Team:</b> Team 11 — GigaChad<br/>"
            "<b>Members:</b> Lalan P, Dhanush K M, Likhith Raj, Manish Shanmukhagouda Hiregoudar<br/>"
            "<b>Dataset:</b> data/team_11_train.csv (2,000 rows → 1,995 clean) &nbsp;|&nbsp; "
            "<b>Target MCU:</b> ESP32-S3-DevKitC-1 N16R8 (240 MHz, 512 KB SRAM, 8 MB PSRAM, 16 MB Flash)<br/>"
            "<b>Repository:</b> https://github.com/hihihi-svg/GigaChad-1",
            S_META,
        )
    ]
    banner = Table([[banner_left], [banner_meta]], colWidths=[17.4 * cm])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, 0), 10),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 1), (-1, 1), 4),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 9),
        ("LINEABOVE", (0, 1), (-1, 1), 0.5, colors.HexColor("#4A6FA5")),
    ]))
    story.append(banner)
    story.append(Spacer(1, 8))

    # KPI Row
    kpis = [
        ("6.48 days", "Final Validation MAE<br/>(Train: 5.11 d; Mean: 60.26 d)"),
        ("1,281 params", "5 → 32 → 32 → 1 MLP<br/>(5,124 B f32 · 1,216 MACs)"),
        ("137.24×", "Batch API Speedup<br/>(400 single vs. 1 batch)"),
        ("37.04 µs", "ESP32-S3 Inference<br/>(128.88 d exact Cloud match)"),
    ]
    kpi_cells = [[Paragraph(v, S_KPI_VAL), Paragraph(l, S_KPI_LBL)] for v, l in kpis]
    kpi_tbl = Table([kpi_cells], colWidths=[4.2 * cm] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (0, 0), 0.6, BORDER),
        ("BOX", (1, 0), (1, 0), 0.6, BORDER),
        ("BOX", (2, 0), (2, 0), 0.6, BORDER),
        ("BOX", (3, 0), (3, 0), 0.6, BORDER),
        ("LINEABOVE", (0, 0), (-1, 0), 2.2, BLUE),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 6))

    # Executive Summary
    story.append(Paragraph("Executive Summary", S_H1))
    story.append(Paragraph(
        "To replace a coarse <i>\"Low Battery\"</i> indicator with an accurate remaining-days estimate for the smart doorbell, "
        "Team 11 (GigaChad) executed all four Module 1 missions end-to-end on Team 11's sensor log (<i>team_11_train.csv</i>). "
        "We audited sensor glitches, established mean and linear baselines, trained and normalised a compact 5→32→32→1 neural network "
        "(cutting validation MAE from <b>60.26 days</b> to <b>6.48 days</b>), served it as a timed FastAPI endpoint on GitHub Codespaces, "
        "and deployed the identical float32 weights onto a physical <b>ESP32-S3</b> microcontroller where it runs in <b>37.04 µs</b> "
        "while matching the cloud API prediction (<b>128.88 days</b>) to two decimal places.",
        S_P,
    ))

    # ---- SECTION 1: MISSION 1 ----
    story.append(Paragraph("1. Mission 1 — Dataset Audit, Glitch Detection &amp; Baselines", S_H1))
    story.append(Paragraph(
        "The dataset <i>data/team_11_train.csv</i> contains <b>2,000 records</b> across 5 sensor inputs "
        "(<i>battery_v</i>, <i>temp_c</i>, <i>rings_per_day</i>, <i>wifi_rssi_dbm</i>, <i>age_months</i>) and the target "
        "<i>days_left</i>. Automated quality checks in <i>mission1/glitch_detection.py</i> confirmed <b>0 missing values</b> and "
        "<b>0 exact duplicate rows</b>, but uncovered physically impossible sensor sentinel values.",
        S_P,
    ))

    glitch_rows = [
        ["Check / Rule", "Flagged Rows", "Diagnostic Interpretation & Action in train.py"],
        ["temp_c == -127°C", "5", "DS18B20 disconnected-sensor sentinel. Dropped in train.py (1,995 clean rows remain)."],
        ["battery_v == 0 V", "12", "Zero-voltage sensor fault (9 of 12 still report >30 days_left). Flagged for API validation."],
        ["wifi_rssi_dbm == 0 dBm", "7", "Impossible 0 dBm RSSI reading (real RSSI is negative dBm). Flagged for API validation."],
        ["IQR / Z-score (>3σ) outliers", "105 / 63", "Mostly legitimate high-usage readings (72 rows >21.5 rings/day) & high days_left; retained."],
    ]
    story.append(styled_table(glitch_rows, col_widths=[4.2 * cm, 2.3 * cm, 10.9 * cm]))
    story.append(Spacer(1, 6))

    # Baseline comparison table
    story.append(Paragraph("1.1 Baseline Progression (80:20 Holdout Split, 1,596 Train / 399 Validation, Seed 0)", S_H2))
    base_rows = [
        ["Model", "Input Scaling", "Val MAE (days)", "Reduction vs. Mean", "Key Takeaway"],
        ["Baseline 1: Predict Mean", "None", "60.26", "—", "Constant prediction; ignores all 5 sensors."],
        ["Baseline 2: Linear Regression (lstsq)", "None", "39.27", "-34.8%", "Misses nonlinear discharge & usage curves."],
        ["Mission 1 MLP (5→32→32→1)", "None (μ=0, σ=1)", "17.22", "-71.4%", "Unscaled inputs slow Adam convergence."],
        ["Mission 2 MLP (5→32→32→1)", "Train Z-score", "6.48", "-89.2%", "Normalisation cuts error by 62.4% vs. M1."],
    ]
    story.append(styled_table(base_rows, col_widths=[4.6 * cm, 2.6 * cm, 2.3 * cm, 2.4 * cm, 5.5 * cm], bold_last=True))
    story.append(Spacer(1, 5))

    # ---- PAGE 2: EDA PLOTS & LINEAR RESIDUALS ----
    story.append(PageBreak())
    story.append(Paragraph("1.2 Exploratory Data Analysis &amp; Nonlinearity", S_H2))
    story.append(Paragraph(
        "Plotting feature distributions and <i>days_left</i> against each sensor revealed strong nonlinearities—particularly the "
        "Li-ion voltage discharge curve (<i>battery_v</i>) and inverse-usage decay (<i>rings_per_day</i>)—explaining why ordinary "
        "least-squares linear regression saturates at 39.27 days MAE and under-predicts extreme remaining-life regimes.",
        S_P,
    ))

    eda_row = Table(
        [[fit_image("mission1/eda_images/histograms.png", 8.5, 6.2),
          fit_image("mission1/eda_images/correlation_heatmap.png", 8.5, 6.2)]],
        colWidths=[8.7 * cm, 8.7 * cm],
    )
    eda_row.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.append(eda_row)
    story.append(Paragraph("Figure 1: Feature distributions across all 6 columns (left) and pairwise correlation heatmap (right).", S_CAP))

    lin_row = Table(
        [[fit_image("mission1/eda_images/battery_v_vs_days_left.png", 8.5, 5.8),
          fit_image("mission1/reports/linear_regression_plot.png", 8.5, 5.8)]],
        colWidths=[8.7 * cm, 8.7 * cm],
    )
    lin_row.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.append(lin_row)
    story.append(Paragraph("Figure 2: Nonlinear battery_v vs. days_left relationship (left) and Linear Regression predicted vs. actual scatter (right).", S_CAP))

    # ---- SECTION 2: MISSION 2 ----
    story.append(Paragraph("2. Mission 2 — Normalisation, Architecture Sweep &amp; Model Introspection", S_H1))
    story.append(Paragraph(
        "Input features span drastically different numerical scales (e.g., <i>battery_v</i> ≈ 3.74 V vs. <i>wifi_rssi_dbm</i> ≈ −65.6 dBm). "
        "Computing Z-score standardisation (<i>(x − μ) / σ</i>) strictly on the <b>1,596 training rows</b> avoids validation leakage "
        "and prevents large-magnitude features from dominating early gradients. Adding training-only normalisation dropped validation MAE "
        "from <b>17.22 days</b> to <b>6.48 days</b> without changing a single weight or layer.",
        S_P,
    ))

    norm_rows = [
        ["Feature", "Training Mean (μ)", "Training Std (σ)", "Physical Unit / Role"],
        ["battery_v", f"{mu[0]:.4f}", f"{sd[0]:.4f}", "Volts (V) — Li-ion cell terminal voltage"],
        ["temp_c", f"{mu[1]:.4f}", f"{sd[1]:.4f}", "Celsius (°C) — Ambient temperature"],
        ["rings_per_day", f"{mu[2]:.4f}", f"{sd[2]:.4f}", "Count/day — Daily doorbell activation load"],
        ["wifi_rssi_dbm", f"{mu[3]:.4f}", f"{sd[3]:.4f}", "dBm — Wi-Fi signal strength (higher = less TX power)"],
        ["age_months", f"{mu[4]:.4f}", f"{sd[4]:.4f}", "Months — Battery cell calendar degradation"],
    ]
    story.append(styled_table(norm_rows, col_widths=[3.2 * cm, 3.0 * cm, 3.0 * cm, 8.2 * cm]))
    story.append(Spacer(1, 6))

    # ---- PAGE 3: ARCHITECTURE SWEEP & PER-LAYER TABLE ----
    story.append(PageBreak())
    story.append(Paragraph("2.1 Multi-Architecture Sweep (10 Configurations, 1,500 Epochs, Adam lr=3e-3)", S_H2))
    story.append(Paragraph(
        "We evaluated hidden widths 4, 8, 16, 32, and 64 across both 1-hidden-layer and 2-hidden-layer MLPs using "
        "<i>mission2/comparison.py</i>. Two hidden layers consistently outperformed single-layer networks, with "
        "<b>5→32→32→1</b> achieving the lowest validation MAE (<b>6.48 days</b> vs. <b>5.11 days</b> training MAE; "
        "generalisation gap of 1.37 days, indicating minimal overfitting). Widening to (64, 64) quadrupled parameters to 4,609 "
        "while slightly worsening validation MAE to 6.73 days.",
        S_P,
    ))

    arch_rows = [
        ["Architecture", "Params", "Val MAE (days)", "Architecture", "Params", "Val MAE (days)"],
        ["5 → 4 → 1", "29", "24.05", "5 → 4 → 4 → 1", "49", "13.34"],
        ["5 → 8 → 1", "57", "24.00", "5 → 8 → 8 → 1", "129", "8.73"],
        ["5 → 16 → 1", "113", "24.03", "5 → 16 → 16 → 1", "385", "8.53"],
        ["5 → 32 → 1", "225", "14.66", "5 → 32 → 32 → 1 (Selected)", "1,281", "6.48"],
        ["5 → 64 → 1", "449", "24.01", "5 → 64 → 64 → 1", "4,609", "6.73"],
    ]
    story.append(styled_table(arch_rows, col_widths=[3.2 * cm, 1.8 * cm, 2.7 * cm, 4.7 * cm, 2.0 * cm, 3.0 * cm]))
    story.append(Spacer(1, 5))

    img_m2 = fit_image("mission2/mission2_comparison.png", 13.5, 6.2)
    img_m2.hAlign = "CENTER"
    story.append(img_m2)
    story.append(Paragraph("Figure 3: Validation MAE vs. parameter count across 1-layer and 2-layer MLP architectures (mission2_comparison.png).", S_CAP))

    story.append(Paragraph("2.2 Dynamic Per-Layer Resource Breakdown (GET /model_info)", S_H2))
    story.append(Paragraph(
        "In <i>app/main.py</i>, <i>GET /model_info</i> iterates dynamically over <i>net.net.modules()</i> to inspect every "
        "<i>torch.nn.Linear</i> layer—guaranteeing exact counts even if the architecture changes. For our selected 5→32→32→1 network:",
        S_P,
    ))
    layer_rows = [
        ["Layer Name", "Shape (in → out)", "Weights + Biases", "Total Params", "Float32 Bytes", "INT8 Bytes", "MACs"],
        ["linear1", "5 → 32", "160 + 32", "192", "768 B", "192 B", "160"],
        ["linear2", "32 → 32", "1,024 + 32", "1,056", "4,224 B", "1,056 B", "1,024"],
        ["linear3", "32 → 1", "32 + 1", "33", "132 B", "33 B", "32"],
        ["Total", "5 → 32 → 32 → 1", "1,216 + 65", "1,281", "5,124 B", "1,281 B", "1,216"],
    ]
    story.append(styled_table(layer_rows, col_widths=[2.2 * cm, 3.0 * cm, 2.8 * cm, 2.3 * cm, 2.5 * cm, 2.3 * cm, 2.3 * cm], bold_last=True))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<b>Expected Unseen Performance:</b> Based on our 399-sample validation MAE (6.48 days) and narrow train–val gap (1.37 days), "
        "we expect an MAE of approximately <b>6.5–7.5 days</b> on the company's 400 unseen test readings.",
        S_P,
    ))

    # ---- PAGE 4: MISSION 3 ----
    story.append(PageBreak())
    story.append(Paragraph("3. Mission 3 — FastAPI Deployment, Input Guards &amp; Latency Profiling", S_H1))
    story.append(Paragraph(
        "We deployed the trained PyTorch model via FastAPI (<i>uvicorn app.main:app --port 8000</i>) with four endpoints: "
        "<i>GET /health</i>, <i>GET /model_info</i>, <i>POST /predict</i>, and <i>POST /predict_batch</i>. Every prediction "
        "instruments <i>parse</i>, <i>normalise</i>, <i>inference</i>, <i>build</i>, and <i>server_total</i> in milliseconds "
        "using <i>time.perf_counter()</i>. Pydantic <i>Field</i> validators enforce physical operating bounds on <i>Reading</i> "
        "(e.g., <i>temp_c ∈ [−40, 85]°C</i>, <i>battery_v ∈ [0, 5.5] V</i>, <i>rings_per_day ∈ [0, 500]</i>, "
        "<i>wifi_rssi_dbm ∈ [−100, 0] dBm</i>, <i>age_months ∈ [0, 120]</i>), returning <b>HTTP 422</b> on out-of-range glitches "
        "(note: tightening <i>battery_v ≥ 2.5 V</i> and <i>wifi_rssi_dbm ≤ −10 dBm</i> further blocks 0 V / 0 dBm disconnect glitches).",
        S_P,
    ))

    story.append(Paragraph("3.1 Round-Trip &amp; Stage-Level Latency Benchmarks (n = 200 requests)", S_H2))
    m3_rows = [
        ["Configuration", "First Req (ms)", "Avg RTT (ms)", "p50 RTT (ms)", "p95 RTT (ms)", "p99 RTT (ms)", "Server Total (ms)"],
        ["Remote Keep-Alive", "273.80", "17.70", "11.85", "23.93", "152.62", "0.317 (p50: 0.288)"],
        ["Remote No-Keep-Alive", "52.97", "47.03", "40.82", "68.17", "172.81", "0.356 (p50: 0.336)"],
        ["Codespaces Localhost", "8.17", "4.89", "4.31", "10.43", "15.04", "0.231 (p50: 0.189)"],
    ]
    story.append(styled_table(m3_rows, col_widths=[3.6 * cm, 2.2 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 2.2 * cm, 3.1 * cm]))
    story.append(Spacer(1, 5))

    m3_stage_rows = [
        ["Server Stage (Localhost Avg)", "Parse", "Normalise", "Inference", "Build", "Server Total", "Net & Framework"],
        ["Measured Time (ms)", "0.009", "0.028", "0.162", "0.017", "0.231 (4.7%)", "4.659 (95.3%)"],
    ]
    story.append(styled_table(m3_stage_rows, col_widths=[4.2 * cm, 1.7 * cm, 2.0 * cm, 2.0 * cm, 1.7 * cm, 2.7 * cm, 3.1 * cm]))
    story.append(Spacer(1, 5))

    m3_imgs = Table(
        [[fit_image("mission3/plots/latency_breakdown.png", 8.5, 5.6),
          fit_image("mission3/plots/latency_comparison.png", 8.5, 5.6)]],
        colWidths=[8.7 * cm, 8.7 * cm],
    )
    m3_imgs.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.append(m3_imgs)
    story.append(Paragraph("Figure 4: Per-stage request latency breakdown (left) and Keep-Alive vs. No-Keep-Alive vs. Localhost comparison (right).", S_CAP))

    story.append(callout_box(
        "Key Mission 3 Findings — Where Time Actually Goes",
        "• <b>Network dominates (&gt;98% remote):</b> Neural network inference takes only <b>0.16–0.20 ms</b>; the remaining 17+ ms is TCP/TLS transport and Codespaces port-forwarding overhead.<br/>"
        "• <b>HTTP Keep-Alive saves 62.4%:</b> Reusing an open TLS/TCP socket drops average latency from <b>47.03 ms</b> (No-Keep-Alive) to <b>17.70 ms</b>, avoiding a ~29 ms handshake penalty per call.<br/>"
        "• <b>Batching yields 137.24× speedup:</b> Processing 400 readings via one <i>/predict_batch</i> call takes <b>11.78 ms</b> vs. <b>1,617.08 ms</b> for 400 individual <i>/predict</i> calls.",
        bg=LIGHT_BG, bar=BLUE,
    ))

    # ---- PAGE 5: MISSION 4 ----
    story.append(PageBreak())
    story.append(Paragraph("4. Mission 4 — ESP32-S3 Edge Feasibility &amp; Hardware Benchmark", S_H1))
    story.append(Paragraph(
        "For the 5→w→w→1 topology, total trainable parameters scale quadratically as <b>P(w) = w<super>2</super> + 8w + 1</b>, "
        "multiply-accumulate operations scale as <b>MACs(w) = w<super>2</super> + 6w</b>, and Float32 working activation buffers scale "
        "linearly as <b>A(w) = (5 + 2w + 1) × 4 bytes</b>. We evaluated feasibility against the ESP32-S3's <b>300 KB (307,200 B) "
        "usable internal SRAM</b> and <b>8 MB (8,388,608 B) OPI PSRAM</b> budgets.",
        S_P,
    ))

    scale_rows = [
        ["Width w", "Params", "Float32 (B)", "INT8 (B)", "Act. (B)", "MACs", "300 KB SRAM (F32 / I8)", "8 MB PSRAM (F32 / I8)", "Est. Time (240 MHz)"],
        ["32*", "1,281", "5,124", "1,281", "280", "1,216", "Yes / Yes", "Yes / Yes", "37.04 µs (meas.)"],
        ["128", "17,409", "69,636", "17,409", "1,048", "17,152", "Yes / Yes", "Yes / Yes", "521.89 µs"],
        ["256", "67,585", "270,340", "67,585", "2,072", "67,072", "Yes / Yes", "Yes / Yes", "2.04 ms"],
        ["512", "266,241", "1,064,964", "266,241", "4,120", "265,216", "No / Yes", "Yes / Yes", "8.07 ms"],
        ["2048", "4,210,689", "16,842,756", "4,210,689", "16,408", "4,206,592", "No / No", "No / Yes", "128.00 ms"],
    ]
    story.append(styled_table(
        scale_rows,
        col_widths=[1.3 * cm, 1.8 * cm, 2.0 * cm, 1.7 * cm, 1.4 * cm, 1.8 * cm, 2.4 * cm, 2.5 * cm, 2.5 * cm],
    ))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "<i>*Width 32 is our deployed model (measured directly on ESP32-S3). Analytical estimates for w &gt; 32 scale linearly by "
        "37 µs × (MACs / 1,216), assuming constant MAC throughput without cache-spill penalties. Exact 300 KB SRAM weight cutoffs "
        "(computed via mission4/sram_cutoff.py): <b>Float32 max width = 273</b> (306,856 B; w=274 exceeds 300 KB) and "
        "<b>INT8 max width = 550</b> (306,901 B; w=551 exceeds 300 KB).</i>",
        S_CAP,
    ))

    story.append(Paragraph("4.1 Live ESP32-S3 Deployment &amp; Cloud Parity Verification", S_H2))
    story.append(Paragraph(
        "We exported all 1,281 Float32 weights, biases, and normalisation constants into <i>esp32_battery/model_weights.h</i> and ran "
        "<i>esp32_battery/battery_inference/battery_inference.ino</i> on a physical ESP32-S3 at 240 MHz. To prevent dead-code "
        "elimination, the 100,000-iteration benchmark slightly perturbs <i>battery_v</i> each iteration and accumulates a checksum.",
        S_P,
    ))

    hw_rows = [
        ["Hardware Verification Metric", "Measured Result", "Notes / Verification"],
        ["Target Hardware & Clock", "ESP32-S3 @ 240 MHz", "Float32 weights in SRAM (5,124 B = 1.67% of 300 KB)"],
        ["Benchmark Workload", "100,000 iterations", "Total runtime: 3,703,903 µs (checksum: 13,047,372.00)"],
        ["Average Inference Latency", "37.0390 µs / call", "~27,000 inf/s; 478× faster than remote Keep-Alive API"],
        ["Fixed-Input Test Vector", "(3.8 V, 28°C, 8/d, −65 dBm, 18 mo)", "Matches exact normalisation + ReLU + non-negative clip"],
        ["ESP32-S3 vs. Cloud FastAPI", "128.88 days vs. 128.88 days", "Exact 2-decimal parity between edge C++ and cloud PyTorch"],
    ]
    story.append(styled_table(hw_rows, col_widths=[4.4 * cm, 5.0 * cm, 8.0 * cm]))
    story.append(Spacer(1, 3))

    story.append(Paragraph("4.2 Architectural Verdict: Edge Inference vs. Cloud API", S_H2))
    evc_rows = [
        ["Criterion", "Edge (On ESP32-S3)", "Cloud (FastAPI Server)", "Winner for Doorbell"],
        ["Latency", "37.04 µs (deterministic, local)", "17.70 ms Keep-Alive / 47.03 ms No-KA", "Edge (478× faster)"],
        ["Privacy", "Sensor logs never leave device", "Usage patterns (rings/day) sent to cloud", "Edge"],
        ["Operating Cost", "$0 recurring server or egress cost", "Ongoing server hosting & bandwidth", "Edge"],
        ["Power Budget", "37 µs active CPU (~negligible µJ)", "Wi-Fi TX/RX radio wake-up (~mJ/call)", "Edge (critical for battery)"],
        ["Wi-Fi Outage", "Works 100% offline", "Fails completely when Wi-Fi is down", "Edge"],
        ["Model Updates", "Requires OTA firmware update", "Instant centralised redeployment", "Cloud"],
    ]
    story.append(styled_table(evc_rows, col_widths=[2.6 * cm, 4.9 * cm, 5.7 * cm, 4.2 * cm]))
    story.append(Spacer(1, 4))

    story.append(callout_box(
        "Deployment Verdict &amp; Team Deliverables (Team 11: GigaChad)",
        "The smart doorbell should <b>run the 5→32→32→1 battery model directly on the ESP32-S3</b> (5,124 B = 1.67% of usable SRAM, "
        "37.04 µs latency, offline-capable, zero Wi-Fi radio drain), while retaining the FastAPI server for fleet analytics and Course Project "
        "Home Hub integration.<br/>"
        "<b>Team 11 (GigaChad):</b> Lalan P, Dhanush K M, Likhith Raj, Manish Shanmukhagouda Hiregoudar (RVCE · AI255TBD Edge AI) · "
        "<b>Repo:</b> https://github.com/hihihi-svg/GigaChad-1",
        bg=colors.HexColor("#EDF7ED"), bar=ACCENT,
    ))

    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    print(f"Generated {OUT_PDF} successfully!")


if __name__ == "__main__":
    build_pdf()
