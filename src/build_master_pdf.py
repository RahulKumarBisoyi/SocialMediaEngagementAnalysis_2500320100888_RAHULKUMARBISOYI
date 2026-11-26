"""Build Master Submission PDF combining SRS, CSV datasets, executed IPYNB, and PPTX."""

import subprocess
from pathlib import Path
import markdown
import pandas as pd
from pptx import Presentation
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
TMP_DIR = ROOT / "reports" / "tmp_pdf"
EDGE_PATH = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
PYTHON_EXE = Path(r"C:\Users\rahul\anaconda3\python.exe")
OUT_PDF = ROOT / "Social_Media_Engagement_Analysis_Master_Submission.pdf"

BASE_CSS = """
<style>
  body { font-family: 'Segoe UI', Arial, sans-serif; margin: 32px; color: #1f2937; line-height: 1.45; font-size: 12px; }
  h1 { color: #0f172a; border-bottom: 2px solid #2563eb; padding-bottom: 6px; font-size: 20px; }
  h2 { color: #1e40af; margin-top: 20px; font-size: 15px; }
  h3 { color: #334155; font-size: 13px; }
  table { border-collapse: collapse; width: 100%; margin: 10px 0 18px 0; font-size: 10.5px; }
  th, td { border: 1px solid #cbd5e1; padding: 5px 7px; text-align: left; }
  th { background-color: #f1f5f9; font-weight: 600; }
  code { background: #f1f5f9; padding: 1px 4px; border-radius: 3px; font-size: 11px; }
  .cover { text-align: center; padding: 80px 20px 40px 20px; page-break-after: always; }
  .cover h1 { border: none; font-size: 28px; color: #1e3a8a; }
  .section-break { page-break-before: always; }
  .slide-card { border: 1px solid #cbd5e1; border-radius: 8px; padding: 18px 22px; margin-bottom: 18px; page-break-inside: avoid; background: #ffffff; }
  .slide-title { font-size: 16px; font-weight: 700; color: #1e3a8a; margin-bottom: 8px; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; }
  .slide-img { max-width: 100%; max-height: 360px; display: block; margin: 10px auto; }
</style>
"""


def html_to_pdf(html_path: Path, pdf_path: Path) -> None:
    cmd = [
        str(EDGE_PATH),
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build_srs_pdf() -> Path:
    srs_md = (ROOT / "SRS.md").read_text(encoding="utf-8")
    srs_html_body = markdown.markdown(srs_md, extensions=["tables", "fenced_code"])
    cover_html = """
    <div class="cover">
      <h1>Project 24: Social Media Engagement Analysis</h1>
      <p style="font-size:16px; color:#334155;"><strong>Master Submission Document</strong></p>
      <p style="font-size:14px;">Submitted by: <strong>Rahul Kumar Bisoyi</strong> (Roll No: <code>2500320100888</code>)</p>
      <p style="font-size:13px; color:#475569;">GitHub: https://github.com/RahulKumarBisoyi/SocialMediaEngagementAnalysis_2500320100888_RAHULKUMARBISOYI</p>
      <hr style="width:60%; margin:24px auto; border:1px solid #cbd5e1;">
      <p style="font-size:13px;">Contents: 1. Software Requirements Specification (SRS) &bull; 2. Dataset CSVs &amp; Quality Logs &bull; 3. Executed Python Notebook (.ipynb) &bull; 4. PowerPoint Presentation (.pptx)</p>
    </div>
    """
    html_path = TMP_DIR / "part1_srs.html"
    pdf_path = TMP_DIR / "part1_srs.pdf"
    html_path.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'>{BASE_CSS}</head><body>{cover_html}{srs_html_body}</body></html>", encoding="utf-8")
    html_to_pdf(html_path, pdf_path)
    return pdf_path


def build_datasets_pdf() -> Path:
    sections = ["<h1>Part 2: Dataset CSVs, Cleaning Log &amp; Verification Tables</h1>"]

    files_to_include = [
        ("Data Quality Cleaning Log (data/clean/data_quality_log.csv)", ROOT / "data" / "clean" / "data_quality_log.csv", None),
        ("10-Post Engagement Rate Verification (reports/sample_10_posts_verification.csv)", ROOT / "reports" / "sample_10_posts_verification.csv", None),
        ("Automated Pipeline Test Results (reports/test_results.csv)", ROOT / "reports" / "test_results.csv", None),
        ("Dimension: Content Types (data/clean/dim_content_type.csv — all 5 rows)", ROOT / "data" / "clean" / "dim_content_type.csv", None),
        ("Dimension: Creators (data/clean/dim_creator.csv — all 30 rows)", ROOT / "data" / "clean" / "dim_creator.csv", None),
        ("Fact Table Sample: Cleaned Posts (data/clean/fact_posts.csv — first 20 of 1,500 rows)", ROOT / "data" / "clean" / "fact_posts.csv", 20),
        ("Raw Fact Sample (data/raw/fact_posts.csv — first 15 of 1,518 rows)", ROOT / "data" / "raw" / "fact_posts.csv", 15),
    ]

    for title, path, limit in files_to_include:
        df = pd.read_csv(path)
        if limit is not None:
            df = df.head(limit)
        sections.append(f"<h2>{title}</h2>")
        sections.append(df.to_html(index=False, border=0))

    html_path = TMP_DIR / "part2_datasets.html"
    pdf_path = TMP_DIR / "part2_datasets.pdf"
    html_path.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'>{BASE_CSS}</head><body>{''.join(sections)}</body></html>", encoding="utf-8")
    html_to_pdf(html_path, pdf_path)
    return pdf_path


def build_ipynb_pdf() -> Path:
    ipynb_path = ROOT / "notebooks" / "Social_Media_Engagement_Analysis.ipynb"
    html_path = TMP_DIR / "part3_notebook.html"
    pdf_path = TMP_DIR / "part3_notebook.pdf"
    subprocess.run(
        [
            str(PYTHON_EXE),
            "-m",
            "jupyter",
            "nbconvert",
            "--to",
            "html",
            str(ipynb_path),
            "--output",
            html_path.stem,
            "--output-dir",
            str(TMP_DIR),
        ],
        check=True,
    )
    html_to_pdf(html_path, pdf_path)
    return pdf_path


def build_pptx_pdf() -> Path:
    pptx_path = ROOT / "presentation" / "Social_Media_Engagement_Analysis.pptx"
    pdf_path = TMP_DIR / "part4_pptx.pdf"

    # Try Microsoft PowerPoint COM export first for exact slide rendering
    try:
        import win32com.client  # type: ignore

        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        presentation = powerpoint.Presentations.Open(str(pptx_path.resolve()), WithWindow=False)
        presentation.SaveAs(str(pdf_path.resolve()), 32)  # 32 = ppSaveAsPDF
        presentation.Close()
        powerpoint.Quit()
        if pdf_path.exists():
            return pdf_path
    except Exception:
        pass

    # Fallback: render all slides from PPTX into styled 16:9 HTML cards + charts + tables
    prs = Presentation(str(pptx_path))
    chart_map = {
        7: ROOT / "reports" / "charts" / "by_content_type.png",
        8: ROOT / "reports" / "charts" / "by_platform.png",
        9: ROOT / "reports" / "charts" / "by_region.png",
        10: ROOT / "reports" / "charts" / "monthly_trend.png",
        11: ROOT / "reports" / "charts" / "day_hour_heatmap.png",
    }

    cards = ["<h1>Part 4: PowerPoint Presentation Slides (12 Slides — 16:9 Executive Deck)</h1>"]
    for idx, slide in enumerate(prs.slides, start=1):
        texts = []
        tables_html = []
        for shape in slide.shapes:
            if shape.has_table:
                tbl = shape.table
                t_rows = []
                for r_i, row in enumerate(tbl.rows):
                    tag = "th" if r_i == 0 else "td"
                    cells = "".join(f"<{tag}>{c.text.strip()}</{tag}>" for c in row.cells)
                    t_rows.append(f"<tr>{cells}</tr>")
                tables_html.append(f"<table>{''.join(t_rows)}</table>")
            elif shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    t = p.text.strip()
                    if t and not t.startswith("Project 24: Social Media Engagement Analysis  |"):
                        texts.append(t)
        title = texts[0] if texts else f"Slide {idx}"
        body_items = texts[1:]
        img_html = ""
        if idx in chart_map and chart_map[idx].exists():
            img_html = f"<img class='slide-img' src='{chart_map[idx].resolve().as_uri()}'/>"
        bullets_html = "".join(f"<li>{t}</li>" for t in body_items)
        cards.append(
            f"<div class='slide-card' style='border-top:4px solid #2563eb;'>"
            f"<div class='slide-title' style='background:#0f172a;color:#fff;padding:8px 12px;border-radius:4px;'>Slide {idx}: {title}</div>"
            f"{''.join(tables_html)}{img_html}<ul>{bullets_html}</ul></div>"
        )

    html_path = TMP_DIR / "part4_pptx.html"
    html_path.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'>{BASE_CSS}</head><body>{''.join(cards)}</body></html>", encoding="utf-8")
    html_to_pdf(html_path, pdf_path)
    return pdf_path


def main() -> None:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    p1 = build_srs_pdf()
    p2 = build_datasets_pdf()
    p3 = build_ipynb_pdf()
    p4 = build_pptx_pdf()

    writer = PdfWriter()
    for part in [p1, p2, p3, p4]:
        reader = PdfReader(str(part))
        for page in reader.pages:
            writer.add_page(page)

    with open(OUT_PDF, "wb") as f:
        writer.write(f)

    total_pages = len(PdfReader(str(OUT_PDF)).pages)
    print(f"Created Master PDF: {OUT_PDF.name} ({total_pages} pages, {OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
