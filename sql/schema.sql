-- Star Schema DDL for Project 24: Social Media Engagement Analysis (SQLite)
-- Oracle SQL Differences:
-- 1. TEXT -> VARCHAR2(100), INTEGER -> NUMBER(10), REAL -> NUMBER(10, 4)
-- 2. DATE values in Oracle use DATE with TO_DATE('YYYY-MM-DD', 'YYYY-MM-DD')

DROP TABLE IF EXISTS fact_posts;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_content_type;
DROP TABLE IF EXISTS dim_creator;

CREATE TABLE dim_creator (
    creator_id       TEXT PRIMARY KEY,
    creator_name     TEXT NOT NULL,
    platform         TEXT NOT NULL CHECK (platform IN ('YouTube', 'Instagram', 'LinkedIn', 'X')),
    primary_category TEXT NOT NULL,
    region           TEXT NOT NULL CHECK (region IN ('North America', 'Europe', 'Asia-Pacific', 'Latin America')),
    follower_count   INTEGER NOT NULL CHECK (follower_count >= 0)
);

CREATE TABLE dim_content_type (
    content_type_id  TEXT PRIMARY KEY,
    content_type     TEXT NOT NULL UNIQUE,
    format_group     TEXT NOT NULL CHECK (format_group IN ('Video', 'Visual', 'Text'))
);

CREATE TABLE dim_date (
    date_id          INTEGER PRIMARY KEY,
    full_date        TEXT NOT NULL UNIQUE,
    year             INTEGER NOT NULL,
    month            INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name       TEXT NOT NULL,
    day_of_week      TEXT NOT NULL,
    day_num          INTEGER NOT NULL CHECK (day_num BETWEEN 1 AND 7),
    is_weekend       INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
);

CREATE TABLE fact_posts (
    post_id          TEXT PRIMARY KEY,
    creator_id       TEXT NOT NULL,
    content_type_id  TEXT NOT NULL,
    date_id          INTEGER NOT NULL,
    post_hour        INTEGER NOT NULL CHECK (post_hour BETWEEN 0 AND 23),
    views            INTEGER NOT NULL CHECK (views >= 0),
    likes            INTEGER NOT NULL CHECK (likes >= 0),
    comments         INTEGER NOT NULL CHECK (comments >= 0),
    shares           INTEGER NOT NULL CHECK (shares >= 0),
    saves            INTEGER NOT NULL CHECK (saves >= 0),
    engagement_rate  REAL NOT NULL CHECK (engagement_rate >= 0),
    is_deleted       INTEGER NOT NULL CHECK (is_deleted IN (0, 1)),
    is_viral_outlier INTEGER NOT NULL CHECK (is_viral_outlier IN (0, 1)),
    FOREIGN KEY (creator_id) REFERENCES dim_creator(creator_id),
    FOREIGN KEY (content_type_id) REFERENCES dim_content_type(content_type_id),
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id)
);
