# Project 24: Social Media Engagement Analysis (HCL Tech Submission)

**Student:** Rahul Kumar Bisoyi (`2500320100888`)  
**Tools:** Python (`pandas`, `numpy`, `matplotlib`, `jupyter`, `python-pptx`), SQLite / Oracle-compatible SQL

## HCL Tech Submission Checklist
- **Python IPYNB File:** [`notebooks/Social_Media_Engagement_Analysis.ipynb`](notebooks/Social_Media_Engagement_Analysis.ipynb)
- **Separate SRS File (with GitHub link & Excel right-corner details):** [`SRS.md`](SRS.md)
- **PowerPoint Presentation:** [`presentation/Social_Media_Engagement_Analysis.pptx`](presentation/Social_Media_Engagement_Analysis.pptx)
- **SQL Star Schema & Queries:** [`sql/schema.sql`](sql/schema.sql), [`sql/queries.sql`](sql/queries.sql)
- **Automated Tests (`6/6 PASS`):** [`tests/test_pipeline.py`](tests/test_pipeline.py) -> [`reports/test_results.csv`](reports/test_results.csv)

## Key Results (Observed)
- **Total Cleaned Posts:** `1,500` (`1,470` active, `30` deleted)
- **Edge Cases Handled:** `33` zero-view active posts, `40` viral outliers (`views > 33,920`)
- **Total Active Views:** `15,184,009` | **Total Active Engagements:** `885,255`
- **Average Engagement Rate:** `5.18%` (Weighted: `5.83%`)
- **Top Content Type:** `Short Video` (`6.66%`) | **Top Region:** `Latin America` (`4,316,884` views)
- **Best Posting Slot:** `Tue` at `20:00` (8 PM)

## How to Run
```powershell
python src/generate_data.py
python src/clean_data.py
python src/load_and_query.py
python src/analyze.py
python tests/test_pipeline.py
python src/build_ppt.py
```
