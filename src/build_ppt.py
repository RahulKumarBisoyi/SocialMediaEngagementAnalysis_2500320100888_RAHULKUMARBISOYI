"""Generate 12-slide PowerPoint presentation (presentation/Social_Media_Engagement_Analysis.pptx)."""

import json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
OUT_DIR = ROOT / "presentation"


def add_bullet_slide(prs: Presentation, title: str, bullets: list[str], font_size: int = 17) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    tf = slide.placeholders[1].text_frame
    tf.clear()
    for i, text in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = text
        p.font.size = Pt(font_size)
        p.space_after = Pt(8)


def add_chart_slide(prs: Presentation, title: str, image_path: Path, caption: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = title
    slide.shapes.add_picture(str(image_path), Inches(0.8), Inches(1.4), width=Inches(8.4))
    tx = slide.shapes.add_textbox(Inches(0.8), Inches(6.35), Inches(8.4), Inches(0.6))
    p = tx.text_frame.paragraphs[0]
    p.text = caption
    p.font.size = Pt(14)
    p.font.color.rgb = RGBColor(80, 80, 80)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))

    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # 1. Title
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Social Media Engagement Analysis"
    slide.placeholders[1].text = (
        "Project 24 — HCL Tech Submission\n"
        "Rahul Kumar Bisoyi (2500320100888)\n"
        "Python | SQLite / Oracle SQL | Jupyter | Streamlit | Power BI"
    )

    # 2. Problem Statement & Business Questions
    add_bullet_slide(
        prs,
        "Problem Statement & 5 Business Questions",
        [
            "Problem: Raw social media exports contain duplicates, deleted posts, zero-view entries, and viral outliers that distort KPIs.",
            "Q1: What are the overall views, total engagements, and engagement rate across active posts?",
            "Q2: How do views and engagement rates trend month-over-month (LAG)?",
            "Q3: Which platforms and creator regions drive the highest engagement?",
            "Q4: Which content types perform best and worst?",
            "Q5: What are the best posting days/hours, and how do edge cases affect totals?",
        ],
    )

    # 3. System Architecture & Tech Stack
    add_bullet_slide(
        prs,
        "End-to-End Architecture & Tech Stack",
        [
            "1. Data Generation (src/generate_data.py): Reproducible synthetic dataset (seed=42, 1,518 raw rows).",
            "2. Data Cleaning (src/clean_data.py): Fixes 12 defect types without silent row drops; logs to data_quality_log.csv.",
            "3. SQL Warehouse (sql/schema.sql & queries.sql): 4-table Star Schema in SQLite with Oracle SQL compatibility notes.",
            "4. Analytics & Reporting (src/analyze.py, .ipynb): 7 PNG charts, kpis.json, and 10-post verification sample.",
            "5. Interactive Dashboard & Testing: Streamlit app (app/streamlit_app.py) + 6/6 automated tests (tests/test_pipeline.py).",
        ],
    )

    # 4. Star Schema Data Model
    add_bullet_slide(
        prs,
        "Star Schema Data Model",
        [
            "fact_posts (1,500 rows): post_id (PK), creator_id (FK), content_type_id (FK), date_id (FK), post_hour, views, likes, comments, shares, saves, engagement_rate, is_deleted, is_viral_outlier.",
            "dim_creator (30 rows): creator_id (PK), creator_name, platform, primary_category, region, follower_count.",
            "dim_content_type (5 rows): content_type_id (PK), content_type, format_group.",
            "dim_date (356 rows): date_id (PK), full_date, year, month, month_name, day_of_week, day_num, is_weekend.",
            "Constraints: Primary Keys, Foreign Keys (PRAGMA foreign_keys = ON), and CHECK constraints on non-negative metrics.",
        ],
        font_size=15,
    )

    # 5. Data Quality Audit
    add_bullet_slide(
        prs,
        "Data Quality Audit (12 Rules Logged)",
        [
            "Duplicate post_id rows: 18 removed (first occurrence kept).",
            "Deleted posts: 30 flagged as is_deleted=1 (standardized from Deleted / deleted / DELETED).",
            "Text standardization: 5 creator platforms + 1 content_type trimmed and normalized.",
            "Missing & invalid values: 20 missing likes, 15 missing comments, 10 missing hours, 12 bad hours, 8 negative views, 10 negative likes fixed.",
            "Zero-view & Viral edge cases: 33 zero-view posts set to 0.0% engagement; 40 viral outliers (>33,920 views) flagged.",
        ],
        font_size=16,
    )

    # 6. Key Performance Indicators
    add_bullet_slide(
        prs,
        "Key Performance Indicators (Observed)",
        [
            f"Total Active Posts: {kpis['active_posts']:,} (Total Cleaned: {kpis['total_posts_cleaned']:,})",
            f"Total Active Views: {kpis['total_views']:,} | Total Engagements: {kpis['total_engagements']:,}",
            f"Average Engagement Rate: {kpis['avg_engagement_rate_pct']}% (Weighted: {kpis['weighted_engagement_rate_pct']}%)",
            f"Top Content Type: {kpis['top_content_type']} ({kpis['top_content_type_eng_rate_pct']}% avg engagement)",
            f"Top Platform: {kpis['top_platform']} ({kpis['top_platform_eng_rate_pct']}%) | Top Region: {kpis['top_region_by_views']}",
            f"Best Posting Slot: {kpis['best_posting_day']} at {kpis['best_posting_hour']}:00",
        ],
    )

    # 7. Chart: Content Type
    add_chart_slide(
        prs,
        "Engagement Rate by Content Type",
        CHARTS_DIR / "by_content_type.png",
        "Short Video (6.66%) and Carousel (5.70%) are High Performing, outperforming Text Post (2.99%) by over 2x.",
    )

    # 8. Chart: Platform Performance
    add_chart_slide(
        prs,
        "Platform Performance Comparison",
        CHARTS_DIR / "by_platform.png",
        "Comparison of average engagement rate and total views across YouTube, Instagram, LinkedIn, and X.",
    )

    # 9. Chart: Region Performance
    add_chart_slide(
        prs,
        "Total Views & Engagement by Region",
        CHARTS_DIR / "by_region.png",
        "Latin America leads in total views (4.32M), while Asia-Pacific leads in average engagement rate (5.26%).",
    )

    # 10. Chart: Monthly Trend
    add_chart_slide(
        prs,
        "Monthly Views & Engagement Trend (2025)",
        CHARTS_DIR / "monthly_trend.png",
        "Views trend upward across 2025; Month-over-Month growth is tracked in SQL using LAG().",
    )

    # 11. Chart: Day x Hour Heatmap
    add_chart_slide(
        prs,
        "Day of Week vs Posting Hour Heatmap",
        CHARTS_DIR / "day_hour_heatmap.png",
        "Evening window (18:00-21:00) consistently produces the strongest engagement, peaking on Tuesdays at 20:00.",
    )

    # 12. Testing, Acceptance & Recommendations
    add_bullet_slide(
        prs,
        "Testing, Acceptance Criteria & Recommendations",
        [
            "Automated Tests (tests/test_pipeline.py): 6/6 PASS (duplicate keys, nulls, ranges, FKs, 10-post math).",
            "Python vs. SQL Reconciliation: Both report 15,184,009 views and 885,255 engagements (0% discrepancy).",
            "Post Health Segmentation: 1,397 Standard, 40 Viral Outliers (25.7% of views), 33 Zero-View, 30 Deleted.",
            "Recommendation 1: Prioritize Short Video and Carousel formats for highest engagement.",
            "Recommendation 2: Schedule key posts in the 18:00-21:00 evening window (especially Tuesday 20:00).",
        ],
        font_size=16,
    )

    out_path = OUT_DIR / "Social_Media_Engagement_Analysis.pptx"
    prs.save(out_path)
    print(f"Saved 12-slide PowerPoint presentation to {out_path}")


if __name__ == "__main__":
    main()
