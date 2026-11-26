# Software Requirements Specification (SRS)
## Project 24: Social Media Engagement Analysis (HCL Tech Submission)

**Student Name:** Rahul Kumar Bisoyi  
**Roll Number:** `2500320100888`  
**Domain:** Sports and Entertainment  
**GitHub Repository:** https://github.com/RahulKumarBisoyi/SocialMediaEngagementAnalysis_2500320100888_RAHULKUMARBISOYI

---

## 1. Introduction
### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, verification, and acceptance requirements for **Project 24: Social Media Engagement Analysis**. The system cleans raw social media post exports, loads a star schema in SQLite/Oracle-compatible SQL, computes engagement KPIs, and delivers a Jupyter Notebook (`.ipynb`) and PowerPoint presentation (`.pptx`).

### 1.2 Scope
- **In Scope:** Reproducible synthetic social media dataset (`seed=42`, 30 creators, 5 content types, 1,500 unique posts across 2025), Python data cleaning & quality logging, SQLite/Oracle SQL star-schema DDL and 7 analytical queries, 10-post engagement rate verification, 4 matplotlib charts, Jupyter Notebook, PowerPoint presentation, and automated tests.
- **Out of Scope:** Live social media API scraping, NLP sentiment analysis on comments, and paid ad-spend ROI modeling.

---

## 2. Overall Description
- **Users:** Data Analyst / Student (runs pipeline & verifies KPIs), Content Strategist (uses insights for format & timing decisions), HCL Tech Evaluator (audits SRS, `.ipynb`, `.pptx`, GitHub repo, and test results).
- **Assumptions:**
  - **Engagement Rate Formula:** `(likes + comments + shares + saves) / views * 100` (explicitly set to `0.0` when `views == 0`).
  - **Deleted Posts:** Retained in `fact_posts` with `is_deleted = 1` for auditability and excluded from active engagement KPIs.
  - **Viral Outliers:** Flagged using `views > Q3 + 3 * IQR` (`33,920` views) with `is_viral_outlier = 1` and kept in the dataset.
- **Tools & Constraints:** Python 3.14 (`pandas`, `numpy`, `matplotlib`, `python-pptx`, `jupyter`), SQLite / Oracle SQL, Power BI / Excel.

---

## 3. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| **FR1** | Generate raw social media CSVs (`dim_creator.csv`, `dim_content_type.csv`, `fact_posts.csv`) with `seed=42` and injected data-quality issues. | High |
| **FR2** | Clean raw CSVs in `src/clean_data.py` (deduplicate `post_id`, standardize text, flag deleted posts, impute missing metrics, clamp negatives, handle zero views, flag viral outliers) and write `data/clean/data_quality_log.csv`. | High |
| **FR3** | Implement a 4-table star schema (`dim_creator`, `dim_content_type`, `dim_date`, `fact_posts`) in `sql/schema.sql` with PKs, FKs, `CHECK` constraints, and Oracle SQL notes. | High |
| **FR4** | Load cleaned CSVs into `data/social_media.db` and run 7 SQL queries (`JOIN`, `GROUP BY`, `CASE`, `LAG()`) in `sql/queries.sql`. | High |
| **FR5** | Compute active KPIs (`reports/kpis.json`), export 10 sample posts (`reports/sample_10_posts_verification.csv`) for engagement rate verification, and save 4 PNG charts. | High |
| **FR6** | Provide an executed Python Jupyter Notebook (`notebooks/Social_Media_Engagement_Analysis.ipynb`) and PowerPoint presentation (`presentation/Social_Media_Engagement_Analysis.pptx`). | High |

---

## 4. Non-Functional Requirements

| ID | Requirement | How It Is Measured |
|---|---|---|
| **NFR1** | **Reproducibility:** Pipeline produces identical outputs on every run. | Fixed `SEED = 42` in `src/generate_data.py`; `kpis.json` values match across runs. |
| **NFR2** | **Data Integrity:** Zero duplicate keys, zero nulls, and zero orphan foreign keys. | `tests/test_pipeline.py` asserts `0` duplicate PKs, `0` nulls, and `0` orphan FKs (`PASS`). |
| **NFR3** | **Cross-Tool Reconciliation:** Python totals must match SQL query totals. | `python_equals_sql_totals` confirms `15,184,009` views and `885,255` engagements in both Python and SQLite. |
| **NFR4** | **Auditability:** No non-duplicate rows are silently dropped during cleaning. | All 12 cleaning rules and affected row counts are logged in `data/clean/data_quality_log.csv`. |

---

## 5. Excel Right-Corner Specifications (Project 24 Alignment)

### 5.1 Core Python / Oracle SQL / Power BI Focus
- Python cleaning of posts data (`src/clean_data.py`, `notebooks/Social_Media_Engagement_Analysis.ipynb`)
- SQL engagement-rate queries (`sql/schema.sql`, `sql/queries.sql` with Oracle SQL compatibility notes)
- Content dashboard visuals (`reports/charts/*.png` and Power BI/Excel layout)

### 5.2 Data Source & Verification Approach
- **Data Source:** Synthetic YouTube/social media post dataset (`seed=42`, `1,518` raw rows -> `1,500` unique posts, `1,470` active, `30` deleted).
- **Verification Approach:** Verify engagement rate formula on 10 sample posts (`reports/sample_10_posts_verification.csv`, max difference = `0.000000`) and reconcile Python vs. SQL totals.

### 5.3 Key Test Cases (All Verified `PASS`)
1. **Zero views:** `33` zero-view active posts safely assigned `engagement_rate = 0.0` (no division-by-zero error).
2. **Deleted posts:** `30` deleted posts (`Deleted`, `deleted`, ` DELETED `) standardized to `is_deleted = 1` and excluded from active KPIs.
3. **Outlier viral posts:** `40` viral outlier posts (`views > 33,920`) flagged as `is_viral_outlier = 1` and tracked separately.

### 5.4 Measurable Acceptance Criteria
- Engagement rate formula documented and verified on 10 posts: **Met** (`0.000000` max error).
- Best posting day and hour found: **Met** (`Tue` and `20:00` / 8 PM).
- Top content types ranked: **Met** (`Short Video` at `6.66%`, `Carousel` at `5.70%`, `Long Video` at `4.79%`, `Static Image` at `3.92%`, `Text Post` at `2.99%`).

### 5.5 Industry-Grade Deliverables Checklist
- Problem statement and KPI definitions (`SRS.md`, `README.md`)
- Star-schema DDL (`sql/schema.sql`)
- Python cleaning script & executed Jupyter Notebook (`src/clean_data.py`, `notebooks/Social_Media_Engagement_Analysis.ipynb`)
- SQL scripts (`sql/schema.sql`, `sql/queries.sql` with Oracle notes)
- Data-quality report (`data/clean/data_quality_log.csv`)
- Insights summary & PowerPoint presentation (`presentation/Social_Media_Engagement_Analysis.pptx`)
- Automated tests (`tests/test_pipeline.py`, `reports/test_results.csv` — `6/6 PASS`)
- GitHub repository (`README.md` + link above)
