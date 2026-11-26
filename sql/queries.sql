-- QUERY 1: q1_overall_kpis
SELECT
    COUNT(*) AS total_active_posts,
    SUM(views) AS total_views,
    SUM(likes + comments + shares + saves) AS total_engagements,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate_pct,
    ROUND(SUM(likes + comments + shares + saves) * 100.0 / NULLIF(SUM(views), 0), 2) AS weighted_engagement_rate_pct
FROM fact_posts
WHERE is_deleted = 0;

-- QUERY 2: q2_monthly_trend_lag
-- Oracle note: LAG() OVER (...) syntax is identical in Oracle 12c+.
WITH monthly_stats AS (
    SELECT
        d.year,
        d.month,
        d.month_name,
        COUNT(*) AS posts_count,
        SUM(f.views) AS total_views,
        SUM(f.likes + f.comments + f.shares + f.saves) AS total_engagements,
        ROUND(AVG(f.engagement_rate), 2) AS avg_engagement_rate_pct
    FROM fact_posts f
    JOIN dim_date d ON f.date_id = d.date_id
    WHERE f.is_deleted = 0
    GROUP BY d.year, d.month, d.month_name
)
SELECT
    year,
    month,
    month_name,
    posts_count,
    total_views,
    total_engagements,
    avg_engagement_rate_pct,
    LAG(total_views) OVER (ORDER BY year, month) AS prev_month_views,
    ROUND(
        (total_views - LAG(total_views) OVER (ORDER BY year, month)) * 100.0
        / NULLIF(LAG(total_views) OVER (ORDER BY year, month), 0),
        2
    ) AS mom_views_growth_pct
FROM monthly_stats
ORDER BY year, month;

-- QUERY 3: q3_engagement_by_region
SELECT
    c.region,
    COUNT(*) AS active_posts,
    SUM(f.views) AS total_views,
    SUM(f.likes + f.comments + f.shares + f.saves) AS total_engagements,
    ROUND(AVG(f.engagement_rate), 2) AS avg_engagement_rate_pct
FROM fact_posts f
JOIN dim_creator c ON f.creator_id = c.creator_id
WHERE f.is_deleted = 0
GROUP BY c.region
ORDER BY avg_engagement_rate_pct DESC;

-- QUERY 4: q4_content_type_ranking
SELECT
    ct.content_type,
    ct.format_group,
    COUNT(*) AS active_posts,
    SUM(f.views) AS total_views,
    ROUND(AVG(f.engagement_rate), 2) AS avg_engagement_rate_pct,
    CASE
        WHEN AVG(f.engagement_rate) >= 5.5 THEN 'High Performing'
        WHEN AVG(f.engagement_rate) >= 4.0 THEN 'Moderate Performing'
        ELSE 'Needs Optimization'
    END AS performance_tier
FROM fact_posts f
JOIN dim_content_type ct ON f.content_type_id = ct.content_type_id
WHERE f.is_deleted = 0
GROUP BY ct.content_type, ct.format_group
ORDER BY avg_engagement_rate_pct DESC;

-- QUERY 5: q5_best_posting_day_hour
-- Oracle note: Replace LIMIT 15 with FETCH FIRST 15 ROWS ONLY.
SELECT
    d.day_of_week,
    d.day_num,
    f.post_hour,
    COUNT(*) AS posts_count,
    ROUND(AVG(f.views), 0) AS avg_views,
    ROUND(AVG(f.engagement_rate), 2) AS avg_engagement_rate_pct
FROM fact_posts f
JOIN dim_date d ON f.date_id = d.date_id
WHERE f.is_deleted = 0
GROUP BY d.day_of_week, d.day_num, f.post_hour
HAVING COUNT(*) >= 3
ORDER BY avg_engagement_rate_pct DESC
LIMIT 15;

-- QUERY 6: q6_top_creators
-- Oracle note: Replace LIMIT 10 with FETCH FIRST 10 ROWS ONLY.
SELECT
    c.creator_id,
    c.creator_name,
    c.platform,
    c.primary_category,
    c.region,
    COUNT(*) AS active_posts,
    SUM(f.views) AS total_views,
    ROUND(AVG(f.engagement_rate), 2) AS avg_engagement_rate_pct
FROM fact_posts f
JOIN dim_creator c ON f.creator_id = c.creator_id
WHERE f.is_deleted = 0
GROUP BY c.creator_id, c.creator_name, c.platform, c.primary_category, c.region
HAVING COUNT(*) >= 20
ORDER BY avg_engagement_rate_pct DESC
LIMIT 10;

-- QUERY 7: q7_post_health_segments
SELECT
    CASE
        WHEN is_deleted = 1 THEN 'Deleted Post'
        WHEN views = 0 THEN 'Zero-View Active Post'
        WHEN is_viral_outlier = 1 THEN 'Viral Outlier Active Post'
        ELSE 'Standard Active Post'
    END AS post_segment,
    COUNT(*) AS post_count,
    SUM(views) AS total_views,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate_pct
FROM fact_posts
GROUP BY post_segment
ORDER BY post_count DESC;
