# Power BI & Excel Implementation Guide

## Power BI Desktop Setup
1. **Load CSVs:** *Get Data -> Text/CSV* -> load `data/clean/fact_posts.csv`, `dim_creator.csv`, `dim_content_type.csv`, `dim_date.csv`.
2. **Star Schema Relationships:** In *Model View*, link `dim_creator[creator_id]`, `dim_content_type[content_type_id]`, and `dim_date[date_id]` to `fact_posts` (`1 to Many`, Single direction).
3. **Mark Date Table:** Select `dim_date` -> *Table tools -> Mark as date table* -> `full_date`.
4. **Core DAX Measures:**
   ```dax
   Active Posts = CALCULATE(COUNTROWS(fact_posts), fact_posts[is_deleted] = 0)
   Total Views = CALCULATE(SUM(fact_posts[views]), fact_posts[is_deleted] = 0)
   Total Engagements = CALCULATE(SUMX(fact_posts, fact_posts[likes] + fact_posts[comments] + fact_posts[shares] + fact_posts[saves]), fact_posts[is_deleted] = 0)
   Avg Engagement Rate (%) = CALCULATE(AVERAGE(fact_posts[engagement_rate]), fact_posts[is_deleted] = 0)
   ```

## Excel Cross-Check Formulas
- **Active Views:** `=SUMIFS(fact_posts[views], fact_posts[is_deleted], 0)` -> `15,184,009`
- **Active Posts:** `=COUNTIF(fact_posts[is_deleted], 0)` -> `1,470`
