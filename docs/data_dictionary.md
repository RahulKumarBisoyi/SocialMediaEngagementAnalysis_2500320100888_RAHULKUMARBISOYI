# Data Dictionary & Star Schema ER Guide

| table | column | type | description | example/rule |
|---|---|---|---|---|
| dim_creator | creator_id | TEXT (PK) | Unique creator ID | `CR001`; Not Null, Unique |
| dim_creator | creator_name | TEXT | Creator display name | `Creator_01` |
| dim_creator | platform | TEXT | Standardized platform | `YouTube`, `Instagram`, `LinkedIn`, `X` |
| dim_creator | primary_category | TEXT | Content niche | `Tech`, `Education`, `Entertainment`, `Fitness`, `Finance` |
| dim_creator | region | TEXT | Geographic region | `North America`, `Europe`, `Asia-Pacific`, `Latin America` |
| dim_creator | follower_count | INTEGER | Follower count | `>= 0` |
| dim_content_type | content_type_id | TEXT (PK) | Unique format ID | `CT01` |
| dim_content_type | content_type | TEXT | Standardized format | `Short Video`, `Long Video`, `Carousel`, `Static Image`, `Text Post` |
| dim_content_type | format_group | TEXT | Format bucket | `Video`, `Visual`, `Text` |
| dim_date | date_id | INTEGER (PK) | YYYYMMDD date key | `20250115` |
| dim_date | full_date | TEXT | ISO date | `2025-01-15` |
| dim_date | year / month / month_name | INTEGER / TEXT | Calendar fields | `2025`, `1..12`, `Jan..Dec` |
| dim_date | day_of_week / day_num / is_weekend | TEXT / INTEGER | Weekday fields | `Mon..Sun`, `1..7`, `0/1` |
| fact_posts | post_id | TEXT (PK) | Unique post ID | `POST00001` |
| fact_posts | creator_id / content_type_id / date_id | FK | Dimension foreign keys | Must exist in dimension tables |
| fact_posts | post_hour | INTEGER | Publish hour | `0..23` |
| fact_posts | views / likes / comments / shares / saves | INTEGER | Engagement metrics | `>= 0` |
| fact_posts | engagement_rate | REAL | `(likes+comments+shares+saves)/views*100` | `0.0` if `views == 0` |
| fact_posts | is_deleted | INTEGER | Deleted post flag | `0` (Active), `1` (Deleted) |
| fact_posts | is_viral_outlier | INTEGER | Viral outlier flag | `1` if `views > 33,920` |
