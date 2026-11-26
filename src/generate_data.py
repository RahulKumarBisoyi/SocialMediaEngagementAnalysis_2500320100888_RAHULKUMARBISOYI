"""Generate synthetic social media engagement dataset into data/raw/ (seed=42)."""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"


def generate_creators(rng: np.random.Generator) -> pd.DataFrame:
    platforms = ["YouTube", "Instagram", "LinkedIn", "X"]
    categories = ["Tech", "Education", "Entertainment", "Fitness", "Finance"]
    regions = ["North America", "Europe", "Asia-Pacific", "Latin America"]

    rows = []
    for idx in range(1, 31):
        rows.append(
            {
                "creator_id": f"CR{idx:03d}",
                "creator_name": f"Creator_{idx:02d}",
                "platform": platforms[int(rng.integers(0, len(platforms)))],
                "primary_category": categories[int(rng.integers(0, len(categories)))],
                "region": regions[int(rng.integers(0, len(regions)))],
                "follower_count": int(rng.integers(5_000, 850_000)),
            }
        )
    df = pd.DataFrame(rows)

    dirty_indices = rng.choice(df.index, size=6, replace=False)
    for i, idx in enumerate(dirty_indices):
        val = df.at[idx, "platform"]
        df.at[idx, "platform"] = f" {val.lower()} " if i % 2 == 0 else val.upper()
    return df


def generate_content_types() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"content_type_id": "CT01", "content_type": "Short Video", "format_group": "Video"},
            {"content_type_id": "CT02", "content_type": "Long Video", "format_group": "Video"},
            {"content_type_id": "CT03", "content_type": "Carousel", "format_group": "Visual"},
            {"content_type_id": "CT04", "content_type": "Static Image", "format_group": "Visual"},
            {"content_type_id": "CT05", "content_type": " text post ", "format_group": "Text"},
        ]
    )


def generate_posts(
    rng: np.random.Generator,
    creators: pd.DataFrame,
    content_types: pd.DataFrame,
    n_posts: int = 1500,
) -> pd.DataFrame:
    dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    creator_ids = creators["creator_id"].tolist()
    ct_ids = content_types["content_type_id"].tolist()

    ct_view_mult = {"CT01": 1.6, "CT02": 1.2, "CT03": 1.0, "CT04": 0.75, "CT05": 0.55}
    ct_eng_mult = {"CT01": 0.065, "CT02": 0.048, "CT03": 0.055, "CT04": 0.038, "CT05": 0.030}

    hour_probs = np.array(
        [
            0.01, 0.01, 0.01, 0.01, 0.01, 0.02,
            0.03, 0.04, 0.05, 0.06, 0.06, 0.06,
            0.07, 0.06, 0.05, 0.05, 0.06, 0.07,
            0.08, 0.08, 0.06, 0.03, 0.02, 0.01,
        ]
    )
    hour_probs = hour_probs / hour_probs.sum()

    rows = []
    for idx in range(1, n_posts + 1):
        creator_id = creator_ids[int(rng.integers(0, len(creator_ids)))]
        ct_id = ct_ids[int(rng.choice(len(ct_ids), p=[0.30, 0.20, 0.22, 0.16, 0.12]))]
        post_date = pd.Timestamp(rng.choice(dates))
        post_hour = int(rng.choice(24, p=hour_probs))

        month_factor = 1.0 + (post_date.month - 1) * 0.025
        evening_boost = 1.25 if 18 <= post_hour <= 21 else 1.0
        base_views = rng.lognormal(mean=8.6, sigma=0.75) * ct_view_mult[ct_id] * month_factor
        views = max(100, int(round(base_views)))

        eng_rate = np.clip(
            rng.normal(loc=ct_eng_mult[ct_id] * evening_boost, scale=0.012),
            0.008,
            0.18,
        )
        total_eng = max(1, int(round(views * eng_rate)))
        likes = int(round(total_eng * 0.68))
        comments = int(round(total_eng * 0.12))
        shares = int(round(total_eng * 0.10))
        saves = max(0, total_eng - likes - comments - shares)

        rows.append(
            {
                "post_id": f"POST{idx:05d}",
                "creator_id": creator_id,
                "content_type_id": ct_id,
                "post_date": post_date.strftime("%Y-%m-%d"),
                "post_hour": float(post_hour),
                "views": float(views),
                "likes": float(likes),
                "comments": float(comments),
                "shares": float(shares),
                "saves": float(saves),
                "status": "Active",
            }
        )

    df = pd.DataFrame(rows)

    zero_view_idx = rng.choice(df.index, size=25, replace=False)
    df.loc[zero_view_idx, ["views", "likes", "comments", "shares", "saves"]] = 0.0

    remaining = df.index.difference(zero_view_idx)
    deleted_idx = rng.choice(remaining, size=30, replace=False)
    status_variants = ["Deleted", "deleted", " DELETED "]
    for i, idx in enumerate(deleted_idx):
        df.at[idx, "status"] = status_variants[i % len(status_variants)]

    remaining = remaining.difference(deleted_idx)
    viral_idx = rng.choice(remaining, size=12, replace=False)
    for idx in viral_idx:
        mult = int(rng.integers(15, 31))
        for col in ["views", "likes", "comments", "shares", "saves"]:
            df.at[idx, col] = float(df.at[idx, col] * mult)

    remaining = remaining.difference(viral_idx)
    miss_likes = rng.choice(remaining, size=20, replace=False)
    df.loc[miss_likes, "likes"] = np.nan

    remaining = remaining.difference(miss_likes)
    miss_comments = rng.choice(remaining, size=15, replace=False)
    df.loc[miss_comments, "comments"] = np.nan

    remaining = remaining.difference(miss_comments)
    miss_hours = rng.choice(remaining, size=10, replace=False)
    df.loc[miss_hours, "post_hour"] = np.nan

    remaining = remaining.difference(miss_hours)
    neg_likes = rng.choice(remaining, size=10, replace=False)
    df.loc[neg_likes, "likes"] = -rng.integers(5, 50, size=10).astype(float)

    remaining = remaining.difference(neg_likes)
    neg_views = rng.choice(remaining, size=8, replace=False)
    df.loc[neg_views, "views"] = -rng.integers(10, 200, size=8).astype(float)

    remaining = remaining.difference(neg_views)
    bad_hours = rng.choice(remaining, size=12, replace=False)
    df.loc[bad_hours[:6], "post_hour"] = 25.0
    df.loc[bad_hours[6:], "post_hour"] = -2.0

    dup_rows = df.sample(n=18, random_state=SEED)
    df = pd.concat([df, dup_rows], ignore_index=True)
    return df


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    creators = generate_creators(rng)
    content_types = generate_content_types()
    posts = generate_posts(rng, creators, content_types, n_posts=1500)

    creators.to_csv(RAW_DIR / "dim_creator.csv", index=False)
    content_types.to_csv(RAW_DIR / "dim_content_type.csv", index=False)
    posts.to_csv(RAW_DIR / "fact_posts.csv", index=False)
    print(f"Generated raw CSVs: creators={len(creators)}, content_types={len(content_types)}, posts={len(posts)}")


if __name__ == "__main__":
    main()
