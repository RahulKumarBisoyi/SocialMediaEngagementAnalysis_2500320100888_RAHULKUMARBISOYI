"""Clean raw CSVs into data/clean/ and log every fix to data_quality_log.csv."""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "clean"
PLATFORM_MAP = {"youtube": "YouTube", "instagram": "Instagram", "linkedin": "LinkedIn", "x": "X"}


def clean_creators(df: pd.DataFrame, log: list[dict]) -> pd.DataFrame:
    df = df.copy()
    normalized = df["platform"].astype(str).str.strip().str.lower().map(PLATFORM_MAP)
    changed = int((df["platform"] != normalized).sum())
    df["platform"] = normalized
    log.append({"issue": "Inconsistent platform casing/whitespace", "rule_applied": "Trim and map to canonical platform names", "rows_affected": changed})
    return df


def clean_content_types(df: pd.DataFrame, log: list[dict]) -> pd.DataFrame:
    df = df.copy()
    normalized = df["content_type"].astype(str).str.strip().str.title()
    changed = int((df["content_type"] != normalized).sum())
    df["content_type"] = normalized
    log.append({"issue": "Inconsistent content_type casing/whitespace", "rule_applied": "Trim and apply title case", "rows_affected": changed})
    return df


def build_dim_date(dates: pd.Series) -> pd.DataFrame:
    unique_dates = pd.Series(sorted(dates.dt.normalize().unique()))
    return pd.DataFrame(
        {
            "date_id": unique_dates.dt.strftime("%Y%m%d").astype(int),
            "full_date": unique_dates.dt.strftime("%Y-%m-%d"),
            "year": unique_dates.dt.year.astype(int),
            "month": unique_dates.dt.month.astype(int),
            "month_name": unique_dates.dt.strftime("%b"),
            "day_of_week": unique_dates.dt.strftime("%a"),
            "day_num": (unique_dates.dt.dayofweek + 1).astype(int),
            "is_weekend": unique_dates.dt.dayofweek.isin([5, 6]).astype(int),
        }
    )


def clean_posts(df: pd.DataFrame, log: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.copy()
    dup_count = int(df.duplicated(subset=["post_id"], keep="first").sum())
    df = df.drop_duplicates(subset=["post_id"], keep="first").reset_index(drop=True)
    log.append({"issue": "Duplicate post_id rows", "rule_applied": "Drop duplicate post_id keeping first occurrence", "rows_affected": dup_count})

    status_norm = df["status"].astype(str).str.strip().str.lower()
    df["is_deleted"] = (status_norm == "deleted").astype(int)
    log.append({"issue": "Deleted posts with inconsistent status text", "rule_applied": "Flag deleted posts as is_deleted=1 (retained for auditability)", "rows_affected": int(df["is_deleted"].sum())})

    for col in ["likes", "comments"]:
        miss = int(df[col].isna().sum())
        df[col] = df[col].fillna(0)
        log.append({"issue": f"Missing {col}", "rule_applied": f"Impute missing {col} with 0", "rows_affected": miss})

    median_hour = int(round(df.loc[df["post_hour"].between(0, 23), "post_hour"].median()))
    miss_hr = int(df["post_hour"].isna().sum())
    df["post_hour"] = df["post_hour"].fillna(median_hour)
    log.append({"issue": "Missing post_hour", "rule_applied": f"Impute missing post_hour with median ({median_hour})", "rows_affected": miss_hr})

    bad_hr_mask = ~df["post_hour"].between(0, 23)
    bad_hr = int(bad_hr_mask.sum())
    df.loc[bad_hr_mask, "post_hour"] = median_hour
    log.append({"issue": "Out-of-range post_hour (<0 or >23)", "rule_applied": f"Replace out-of-range post_hour with median ({median_hour})", "rows_affected": bad_hr})

    for col in ["views", "likes"]:
        neg = int((df[col] < 0).sum())
        df.loc[df[col] < 0, col] = 0
        log.append({"issue": f"Negative {col}", "rule_applied": f"Clamp negative {col} to 0", "rows_affected": neg})

    for col in ["post_hour", "views", "likes", "comments", "shares", "saves"]:
        df[col] = df[col].round().astype(int)

    zero_views = int((df["views"] == 0).sum())
    total_eng = df["likes"] + df["comments"] + df["shares"] + df["saves"]
    df["engagement_rate"] = np.where(df["views"] > 0, (total_eng / df["views"]) * 100.0, 0.0).round(4)
    log.append({"issue": "Zero-view posts (division by zero)", "rule_applied": "Set engagement_rate=0.0 when views==0", "rows_affected": zero_views})

    active_views = df.loc[(df["is_deleted"] == 0) & (df["views"] > 0), "views"]
    q1, q3 = active_views.quantile(0.25), active_views.quantile(0.75)
    threshold = q3 + 3.0 * (q3 - q1)
    df["is_viral_outlier"] = ((df["views"] > threshold) & (df["is_deleted"] == 0)).astype(int)
    log.append({"issue": "Extreme viral outlier posts", "rule_applied": f"Flag views > Q3 + 3*IQR ({threshold:,.0f}) as is_viral_outlier=1", "rows_affected": int(df["is_viral_outlier"].sum())})

    parsed_dates = pd.to_datetime(df["post_date"])
    dim_date = build_dim_date(parsed_dates)
    df["date_id"] = parsed_dates.dt.strftime("%Y%m%d").astype(int)

    fact_cols = [
        "post_id", "creator_id", "content_type_id", "date_id", "post_hour",
        "views", "likes", "comments", "shares", "saves",
        "engagement_rate", "is_deleted", "is_viral_outlier",
    ]
    return df[fact_cols], dim_date


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    log: list[dict] = []
    creators = clean_creators(pd.read_csv(RAW_DIR / "dim_creator.csv"), log)
    content_types = clean_content_types(pd.read_csv(RAW_DIR / "dim_content_type.csv"), log)
    posts, dim_date = clean_posts(pd.read_csv(RAW_DIR / "fact_posts.csv"), log)

    creators.to_csv(CLEAN_DIR / "dim_creator.csv", index=False)
    content_types.to_csv(CLEAN_DIR / "dim_content_type.csv", index=False)
    dim_date.to_csv(CLEAN_DIR / "dim_date.csv", index=False)
    posts.to_csv(CLEAN_DIR / "fact_posts.csv", index=False)
    pd.DataFrame(log).to_csv(CLEAN_DIR / "data_quality_log.csv", index=False)
    print("Cleaning complete.")


if __name__ == "__main__":
    main()
