# Viva Questions & Answers (Project 24)

1. **Q: Why did you use a Star Schema?**  
   **A:** It separates facts (`fact_posts`) from descriptive attributes (`dim_creator`, `dim_content_type`, `dim_date`), prevents redundancy, and enforces foreign-key integrity.
2. **Q: How did you handle zero-view posts?**  
   **A:** `33` zero-view active posts are assigned `engagement_rate = 0.0` in Python and guarded with `NULLIF(SUM(views), 0)` in SQL to avoid division-by-zero.
3. **Q: Why keep deleted posts and viral outliers in `fact_posts`?**  
   **A:** Instead of silently dropping rows, we flag them (`is_deleted = 1`, `is_viral_outlier = 1`) for full auditability and clean filtering.
4. **Q: How do you prove Python and SQL agree?**  
   **A:** `tests/test_pipeline.py` reconciles Python active totals against `q1_overall_kpis.csv` (`15,184,009` views and `885,255` engagements).
5. **Q: What are your top actionable insights?**  
   **A:** `Short Video` (`6.66%`) and `Carousel` (`5.70%`) lead engagement; `20:00` on `Tue` is the peak posting slot.
