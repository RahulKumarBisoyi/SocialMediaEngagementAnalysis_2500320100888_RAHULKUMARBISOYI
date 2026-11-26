"""Generate an eye-catching 16:9 executive PowerPoint presentation (12 slides)."""

import json
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
OUT_DIR = ROOT / "presentation"

# Modern Slate & Cobalt Palette
NAVY = RGBColor(15, 23, 42)       # #0F172A
BLUE = RGBColor(37, 99, 235)      # #2563EB
SKY = RGBColor(56, 189, 248)      # #38BDF8
TEAL = RGBColor(13, 148, 136)     # #0D9488
AMBER = RGBColor(217, 119, 6)     # #D97706
CORAL = RGBColor(225, 29, 72)     # #E11D48
BG_LIGHT = RGBColor(248, 250, 252)  # #F8FAFC
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)  # #CBD5E1
TEXT_DARK = RGBColor(30, 41, 59)  # #1E293B
TEXT_MUTED = RGBColor(100, 116, 139)  # #64748B


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header_footer(slide, title: str, subtitle: str, slide_num: int) -> None:
    set_bg(slide, BG_LIGHT)
    # Top navy header bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Blue accent strip
    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.05), Inches(13.333), Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()

    # Title & subtitle text
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.14), Inches(11.5), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = "Segoe UI"
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(12)
    p2.font.color.rgb = SKY

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.1), Inches(12.1), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"Project 24: Social Media Engagement Analysis  |  Rahul Kumar Bisoyi (2500320100888)  |  Slide {slide_num} of 12"
    fp.font.name = "Segoe UI"
    fp.font.size = Pt(10)
    fp.font.color.rgb = TEXT_MUTED
    fp.alignment = PP_ALIGN.RIGHT


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str,
    lines: list[str],
    accent_color: RGBColor = BLUE,
    font_size: int = 13,
) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    # Top accent bar inside card
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.09))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent_color
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.18), Inches(width - 0.4), Inches(height - 0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    h = tf.paragraphs[0]
    h.text = heading
    h.font.name = "Segoe UI"
    h.font.size = Pt(15)
    h.font.bold = True
    h.font.color.rgb = NAVY
    h.space_after = Pt(8)

    for line in lines:
        p = tf.add_paragraph()
        p.text = f"•  {line}"
        p.font.name = "Segoe UI"
        p.font.size = Pt(font_size)
        p.font.color.rgb = TEXT_DARK
        p.space_after = Pt(5)


def add_kpi_tile(slide, left: float, top: float, width: float, height: float, label: str, value: str, sub: str, color: RGBColor) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.06
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.22), Inches(width - 0.36), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p_lbl = tf.paragraphs[0]
    p_lbl.text = label.upper()
    p_lbl.font.name = "Segoe UI"
    p_lbl.font.size = Pt(11)
    p_lbl.font.bold = True
    p_lbl.font.color.rgb = TEXT_MUTED

    p_val = tf.add_paragraph()
    p_val.text = value
    p_val.font.name = "Segoe UI"
    p_val.font.size = Pt(30)
    p_val.font.bold = True
    p_val.font.color.rgb = NAVY
    p_val.space_before = Pt(4)
    p_val.space_after = Pt(4)

    p_sub = tf.add_paragraph()
    p_sub.text = sub
    p_sub.font.name = "Segoe UI"
    p_sub.font.size = Pt(11)
    p_sub.font.color.rgb = color


def add_chart_slide(prs: Presentation, slide_num: int, title: str, subtitle: str, image_path: Path, takeaway: str, accent: RGBColor) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, title, subtitle, slide_num)

    # White frame for chart
    frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.3), Inches(12.13), Inches(4.85))
    frame.adjustments[0] = 0.02
    frame.fill.solid()
    frame.fill.fore_color.rgb = WHITE
    frame.line.color.rgb = BORDER
    frame.line.width = Pt(1)

    slide.shapes.add_picture(str(image_path), Inches(1.35), Inches(1.42), height=Inches(4.6))

    # Bottom takeaway banner
    banner = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(6.28), Inches(12.13), Inches(0.68))
    banner.adjustments[0] = 0.1
    banner.fill.solid()
    banner.fill.fore_color.rgb = WHITE
    banner.line.color.rgb = accent
    banner.line.width = Pt(1.5)

    tb = slide.shapes.add_textbox(Inches(0.85), Inches(6.38), Inches(11.6), Inches(0.5))
    p = tb.text_frame.paragraphs[0]
    p.text = f"Key Insight:  {takeaway}"
    p.font.name = "Segoe UI"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = NAVY


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: Hero Title Slide
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)
    stripe = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = BLUE
    stripe.line.fill.background()

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.35), Inches(3.8), Inches(0.45))
    badge.adjustments[0] = 0.5
    badge.fill.solid()
    badge.fill.fore_color.rgb = BLUE
    badge.line.fill.background()
    bp = badge.text_frame.paragraphs[0]
    bp.text = "HCL TECH PROJECT 24  |  DATA ANALYTICS"
    bp.font.name = "Segoe UI"
    bp.font.size = Pt(11)
    bp.font.bold = True
    bp.font.color.rgb = WHITE
    bp.alignment = PP_ALIGN.CENTER

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(2.05), Inches(11.2), Inches(2.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "Social Media Engagement Analysis"
    p1.font.name = "Segoe UI"
    p1.font.size = Pt(46)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = "End-to-End Python Cleaning, Star-Schema SQL Warehouse, & Engagement Analytics"
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(20)
    p2.font.color.rgb = SKY
    p2.space_before = Pt(12)

    meta = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(5.05), Inches(11.2), Inches(1.25))
    meta.adjustments[0] = 0.08
    meta.fill.solid()
    meta.fill.fore_color.rgb = RGBColor(30, 41, 59)
    meta.line.color.rgb = BLUE
    mtf = meta.text_frame
    mtf.word_wrap = True
    mp1 = mtf.paragraphs[0]
    mp1.text = "  Submitted by: Rahul Kumar Bisoyi   |   Roll No: 2500320100888"
    mp1.font.name = "Segoe UI"
    mp1.font.size = Pt(15)
    mp1.font.bold = True
    mp1.font.color.rgb = WHITE
    mp2 = mtf.add_paragraph()
    mp2.text = "  Tech Stack: Python (pandas, matplotlib, jupyter, streamlit)  •  SQLite & Oracle SQL  •  Power BI / Excel"
    mp2.font.name = "Segoe UI"
    mp2.font.size = Pt(13)
    mp2.font.color.rgb = RGBColor(203, 213, 225)
    mp2.space_before = Pt(6)

    # SLIDE 2: Problem Statement & Business Questions
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, "Problem Statement & Business Questions", "Defining the analytical scope and measurable project goals", 2)
    add_card(
        s2, 0.6, 1.35, 5.8, 5.45,
        "The Challenge",
        [
            "Creators publish across multiple platforms without unified engagement tracking.",
            "Raw exports contain duplicate post IDs, deleted records, and zero-view posts.",
            "Negative/missing metrics and extreme viral spikes distort average performance.",
            "Engagement Rate Formula: (likes + comments + shares + saves) / views × 100.",
        ],
        CORAL, 14,
    )
    add_card(
        s2, 6.75, 1.35, 5.95, 5.45,
        "5 Core Business Questions",
        [
            "Q1: What are total active views, engagements, and engagement rate?",
            "Q2: How do views and engagement trend month-over-month (SQL LAG)?",
            "Q3: Which platforms & regions drive the highest reach and engagement?",
            "Q4: Which content formats (Short Video, Carousel, etc.) rank highest?",
            "Q5: What are the peak posting hours/days, and how do edge cases behave?",
        ],
        BLUE, 14,
    )

    # SLIDE 3: System Architecture
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, "End-to-End Pipeline Architecture", "Reproducible 5-stage workflow from raw CSVs to verified dashboards", 3)
    stages = [
        ("1. Generate", "src/generate_data.py\nSeed=42 synthetic raw CSVs\n1,518 rows + injected defects", BLUE),
        ("2. Clean", "src/clean_data.py\n12 rules logged, 0 silent drops\ndata_quality_log.csv", TEAL),
        ("3. SQL Warehouse", "sql/schema.sql & queries.sql\n4-table Star Schema\n7 SQLite/Oracle queries", AMBER),
        ("4. Analyze", "src/analyze.py & .ipynb\n7 PNG charts, kpis.json\n10-post verification", CORAL),
        ("5. Test & Present", "tests/test_pipeline.py\n6/6 PASS reconciliation\nStreamlit + 12-slide PPTX", NAVY),
    ]
    for i, (st_title, st_body, st_col) in enumerate(stages):
        left = 0.55 + i * 2.5
        card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(1.8), Inches(2.25), Inches(4.2))
        card.adjustments[0] = 0.06
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = st_col
        card.line.width = Pt(2)

        hdr = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(1.8), Inches(2.25), Inches(0.65))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = st_col
        hdr.line.fill.background()
        hp = hdr.text_frame.paragraphs[0]
        hp.text = st_title
        hp.font.name = "Segoe UI"
        hp.font.size = Pt(15)
        hp.font.bold = True
        hp.font.color.rgb = WHITE
        hp.alignment = PP_ALIGN.CENTER

        btb = s3.shapes.add_textbox(Inches(left + 0.12), Inches(2.65), Inches(2.0), Inches(3.1))
        btf = btb.text_frame
        btf.word_wrap = True
        bp = btf.paragraphs[0]
        bp.text = st_body
        bp.font.name = "Segoe UI"
        bp.font.size = Pt(13)
        bp.font.color.rgb = TEXT_DARK

    # SLIDE 4: Star Schema Data Model
    s4 = prs.slides.add_slide(blank)
    add_header_footer(s4, "Star Schema Data Model", "Normalized 4-table warehouse with PKs, FKs, and CHECK constraints", 4)
    add_card(
        s4, 0.6, 1.35, 6.1, 5.45,
        "Fact Table: fact_posts (1,500 rows)",
        [
            "PK: post_id (TEXT)",
            "FKs: creator_id, content_type_id, date_id",
            "Metrics: post_hour (0–23), views, likes, comments, shares, saves",
            "Derived: engagement_rate (REAL, >= 0)",
            "Audit Flags: is_deleted (0/1), is_viral_outlier (0/1)",
            "Oracle SQL ready: VARCHAR2, NUMBER, FETCH FIRST N ROWS ONLY",
        ],
        BLUE, 13,
    )
    add_card(
        s4, 7.0, 1.35, 5.7, 1.7,
        "dim_creator (30 rows)",
        ["PK: creator_id | platform, primary_category, region, follower_count"],
        TEAL, 12,
    )
    add_card(
        s4, 7.0, 3.22, 5.7, 1.7,
        "dim_content_type (5 rows)",
        ["PK: content_type_id | Short Video, Long Video, Carousel, Static Image, Text Post"],
        AMBER, 12,
    )
    add_card(
        s4, 7.0, 5.09, 5.7, 1.7,
        "dim_date (356 rows)",
        ["PK: date_id (YYYYMMDD) | full_date, year, month, day_of_week, is_weekend"],
        CORAL, 12,
    )

    # SLIDE 5: Data Quality Audit Table
    s5 = prs.slides.add_slide(blank)
    add_header_footer(s5, "Data Quality Audit Log", "All 12 defects fixed cleanly and recorded in data_quality_log.csv", 5)
    rows_data = [
        ("Issue Detected", "Cleaning Rule Applied", "Rows Affected"),
        ("Duplicate post_id rows", "Drop duplicates keeping first occurrence", "18"),
        ("Deleted posts (mixed casing)", "Flag is_deleted = 1 (retained for auditability)", "30"),
        ("Inconsistent platform / content_type", "Trim whitespace & normalize canonical casing", "6"),
        ("Missing likes / comments / post_hour", "Impute likes & comments = 0; hour = median (14)", "45"),
        ("Invalid post_hour (<0 or >23)", "Replace out-of-range hours with median (14)", "12"),
        ("Negative views / likes", "Clamp negative metric values to 0", "18"),
        ("Zero-view posts (division by zero)", "Set engagement_rate = 0.0 when views == 0", "33"),
        ("Extreme viral outliers", "Flag views > Q3 + 3*IQR (33,920) as is_viral_outlier = 1", "40"),
    ]
    tbl_shape = s5.shapes.add_table(len(rows_data), 3, Inches(0.6), Inches(1.4), Inches(12.13), Inches(5.3))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(4.0)
    tbl.columns[1].width = Inches(6.33)
    tbl.columns[2].width = Inches(1.8)
    for r_idx, row in enumerate(rows_data):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if r_idx == 0 else (WHITE if r_idx % 2 == 1 else RGBColor(241, 245, 249))
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Segoe UI"
            p.font.size = Pt(12 if r_idx > 0 else 13)
            p.font.bold = r_idx == 0 or c_idx == 2
            p.font.color.rgb = WHITE if r_idx == 0 else TEXT_DARK
            if c_idx == 2:
                p.alignment = PP_ALIGN.CENTER

    # SLIDE 6: KPI Dashboard Cards
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "Executive KPI Summary", "Observed metrics across 1,470 active posts in 2025", 6)
    add_kpi_tile(s6, 0.6, 1.45, 2.85, 2.25, "Active Posts", f"{kpis['active_posts']:,}", "+30 deleted flagged", BLUE)
    add_kpi_tile(s6, 3.7, 1.45, 2.85, 2.25, "Total Views", f"{kpis['total_views']/1e6:.2f}M", f"{kpis['total_views']:,} exact", TEAL)
    add_kpi_tile(s6, 6.8, 1.45, 2.85, 2.25, "Engagements", f"{kpis['total_engagements']/1e3:.1f}K", "Likes+Comments+Shares+Saves", AMBER)
    add_kpi_tile(s6, 9.9, 1.45, 2.85, 2.25, "Avg Eng. Rate", f"{kpis['avg_engagement_rate_pct']}%", f"Weighted: {kpis['weighted_engagement_rate_pct']}%", CORAL)

    add_card(
        s6, 0.6, 4.05, 5.95, 2.75,
        "Top Performers",
        [
            f"Best Content Type: {kpis['top_content_type']} ({kpis['top_content_type_eng_rate_pct']}% avg eng.)",
            f"Top Platform: {kpis['top_platform']} ({kpis['top_platform_eng_rate_pct']}% avg eng.)",
            f"Top Region by Views: {kpis['top_region_by_views']} (4.32M views)",
        ],
        TEAL, 13,
    )
    add_card(
        s6, 6.8, 4.05, 5.95, 2.75,
        "Timing & Edge Cases",
        [
            f"Peak Posting Slot: {kpis['best_posting_day']} at {kpis['best_posting_hour']}:00",
            f"Zero-View Active Posts: {kpis['zero_view_active_posts']} (0.0% rate)",
            f"Viral Outliers: {kpis['viral_outlier_posts']} posts (25.7% of total views)",
        ],
        BLUE, 13,
    )

    # SLIDES 7-11: Chart Slides
    add_chart_slide(
        prs, 7, "Content Type Performance", "Comparing engagement rates across all 5 post formats",
        CHARTS_DIR / "by_content_type.png",
        "Short Video (6.66%) and Carousel (5.70%) are High Performing, beating Text Post (2.99%) by >2x.",
        CORAL,
    )
    add_chart_slide(
        prs, 8, "Platform Performance Comparison", "Reach and engagement across YouTube, Instagram, LinkedIn, and X",
        CHARTS_DIR / "by_platform.png",
        f"{kpis['top_platform']} leads average engagement ({kpis['top_platform_eng_rate_pct']}%) across active creator posts.",
        BLUE,
    )
    add_chart_slide(
        prs, 9, "Regional Reach & Engagement", "Creator performance across 4 global regions",
        CHARTS_DIR / "by_region.png",
        "Latin America leads total views (4.32M), while Asia-Pacific leads average engagement rate (5.26%).",
        TEAL,
    )
    add_chart_slide(
        prs, 10, "Monthly Views & Engagement Trend", "2025 seasonality and Month-over-Month SQL LAG() tracking",
        CHARTS_DIR / "monthly_trend.png",
        "Total monthly views trend steadily upward across 2025 while engagement rate stays resilient (~5.2%).",
        AMBER,
    )
    add_chart_slide(
        prs, 11, "Posting Day x Hour Heatmap", "Optimal publishing schedule across 7 days and 24 hours",
        CHARTS_DIR / "day_hour_heatmap.png",
        "The 18:00–21:00 evening window consistently outperforms, peaking on Tuesdays at 20:00 (8 PM).",
        BLUE,
    )

    # SLIDE 12: Verification, Acceptance & Recommendations
    s12 = prs.slides.add_slide(blank)
    add_header_footer(s12, "Verification, Acceptance & Recommendations", "Automated test results and actionable strategy", 12)
    add_card(
        s12, 0.6, 1.35, 5.9, 5.45,
        "Verification & Acceptance (6/6 PASS)",
        [
            "no_duplicate_keys: 0 duplicate PKs across all 4 tables.",
            "no_missing_required_fields: 0 null cells in cleaned CSVs.",
            "referential_integrity: 0 orphan foreign keys.",
            "python_equals_sql_totals: 15,184,009 views & 885,255 eng match 100%.",
            "sample_10_posts_engagement_rate: 10 posts verified (0.000000 diff).",
        ],
        TEAL, 13,
    )
    add_card(
        s12, 6.8, 1.35, 5.9, 5.45,
        "Actionable Recommendations",
        [
            "Double down on Short Video (6.66%) and Carousel (5.70%) formats.",
            "Schedule high-priority posts during 18:00–21:00 (peak: Tue 20:00).",
            "Optimize or repurpose low-performing Text Posts (2.99%) into Carousels.",
            "Keep viral outliers flagged separately so baseline KPIs stay realistic.",
            "Use the Streamlit dashboard & Power BI model for weekly tracking.",
        ],
        BLUE, 13,
    )

    out_path = OUT_DIR / "Social_Media_Engagement_Analysis.pptx"
    prs.save(out_path)
    print(f"Saved upgraded 16:9 PowerPoint presentation to {out_path}")


if __name__ == "__main__":
    main()
