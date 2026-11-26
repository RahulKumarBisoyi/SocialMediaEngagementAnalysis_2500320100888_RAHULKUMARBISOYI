"""Compute KPIs, export 10-post verification sample, and save 7 PNG charts."""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "clean"
REPORTS_DIR = ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    creators = pd.read_csv(CLEAN_DIR / "dim_creator.csv")
    content_types = pd.read_csv(CLEAN_DIR / "dim_content_type.csv")
    dates = pd.read_csv(CLEAN_DIR / "dim_date.csv")
    posts = pd.read_csv(CLEAN_DIR / "fact_posts.csv")

    active = (
        posts[posts["is_deleted"] == 0]
        .merge(creators, on="creator_id", how="left")
        .merge(content_types, on="content_type_id", how="left")
        .merge(dates, on="date_id", how="left")
    )
    active["total_engagements"] = active["likes"] + active["comments"] + active["shares"] + active["saves"]

    total_views = int(active["views"].sum())
    total_eng = int(active["total_engagements"].sum())
    ct_summary = active.groupby("content_type", as_index=False)["engagement_rate"].mean().sort_values("engagement_rate", ascending=False)
    reg_summary = active.groupby("region", as_index=False)["views"].sum().sort_values("views", ascending=False)
    plat_summary = active.groupby("platform", as_index=False).agg(views=("views", "sum"), avg_eng=("engagement_rate", "mean")).sort_values("avg_eng", ascending=False)
    hour_summary = active.groupby("post_hour", as_index=False)["engagement_rate"].mean().sort_values("engagement_rate", ascending=False)
    day_summary = active.groupby("day_of_week", as_index=False)["engagement_rate"].mean().sort_values("engagement_rate", ascending=False)

    kpis = {
        "total_posts_cleaned": int(len(posts)),
        "deleted_posts": int((posts["is_deleted"] == 1).sum()),
        "active_posts": int(len(active)),
        "zero_view_active_posts": int((active["views"] == 0).sum()),
        "viral_outlier_posts": int((active["is_viral_outlier"] == 1).sum()),
        "total_views": total_views,
        "total_engagements": total_eng,
        "avg_engagement_rate_pct": round(float(active["engagement_rate"].mean()), 2),
        "weighted_engagement_rate_pct": round((total_eng / total_views) * 100.0, 2) if total_views > 0 else 0.0,
        "top_content_type": str(ct_summary.iloc[0]["content_type"]),
        "top_content_type_eng_rate_pct": round(float(ct_summary.iloc[0]["engagement_rate"]), 2),
        "top_platform": str(plat_summary.iloc[0]["platform"]),
        "top_platform_eng_rate_pct": round(float(plat_summary.iloc[0]["avg_eng"]), 2),
        "top_region_by_views": str(reg_summary.iloc[0]["region"]),
        "best_posting_hour": int(hour_summary.iloc[0]["post_hour"]),
        "best_posting_day": str(day_summary.iloc[0]["day_of_week"]),
    }
    (REPORTS_DIR / "kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    sample_10 = active[active["views"] > 0].head(10)[["post_id", "views", "likes", "comments", "shares", "saves", "total_engagements", "engagement_rate"]].copy()
    sample_10["recomputed_engagement_rate"] = ((sample_10["total_engagements"] / sample_10["views"]) * 100.0).round(4)
    sample_10.to_csv(REPORTS_DIR / "sample_10_posts_verification.csv", index=False)

    # Chart 1: Monthly Trend
    monthly = active.groupby(["month", "month_name"], as_index=False).agg(total_views=("views", "sum"), avg_eng=("engagement_rate", "mean")).sort_values("month")
    fig, ax1 = plt.subplots(figsize=(9, 4.5))
    ax1.bar(monthly["month_name"], monthly["total_views"] / 1e6, color="#4C78A8", alpha=0.8)
    ax1.set_title("Monthly Total Views & Average Engagement Rate (2025)", fontweight="bold")
    ax1.set_xlabel("Month")
    ax1.set_ylabel("Total Views (Millions)", color="#4C78A8")
    ax2 = ax1.twinx()
    ax2.plot(monthly["month_name"], monthly["avg_eng"], color="#F58518", marker="o", linewidth=2)
    ax2.set_ylabel("Avg Engagement Rate (%)", color="#F58518")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "monthly_trend.png", dpi=150)
    plt.close(fig)

    # Chart 2: By Region
    reg = active.groupby("region", as_index=False).agg(total_views=("views", "sum"), avg_eng=("engagement_rate", "mean")).sort_values("total_views", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.barh(reg["region"], reg["total_views"] / 1e6, color="#54A24B")
    ax.set_title("Total Active Views by Creator Region", fontweight="bold")
    ax.set_xlabel("Total Views (Millions)")
    for bar, eng in zip(bars, reg["avg_eng"]):
        ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2, f"{eng:.2f}% avg eng", va="center", fontsize=9)
    ax.set_xlim(0, reg["total_views"].max() / 1e6 * 1.25)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "by_region.png", dpi=150)
    plt.close(fig)

    # Chart 3: By Content Type
    ct_sorted = ct_summary.sort_values("engagement_rate", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.barh(ct_sorted["content_type"], ct_sorted["engagement_rate"], color="#E45756")
    ax.set_title("Average Engagement Rate by Content Type", fontweight="bold")
    ax.set_xlabel("Average Engagement Rate (%)")
    for bar in bars:
        ax.text(bar.get_width() + 0.08, bar.get_y() + bar.get_height() / 2, f"{bar.get_width():.2f}%", va="center", fontsize=9)
    ax.set_xlim(0, ct_sorted["engagement_rate"].max() * 1.18)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "by_content_type.png", dpi=150)
    plt.close(fig)

    # Chart 4: Best Posting Hours
    hr_sorted = active.groupby("post_hour", as_index=False)["engagement_rate"].mean().sort_values("post_hour")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(hr_sorted["post_hour"], hr_sorted["engagement_rate"], marker="o", color="#72B7B2", linewidth=2)
    ax.axvspan(18, 21, color="#FFBE7D", alpha=0.25, label="Peak Window (18:00-21:00)")
    ax.set_title("Average Engagement Rate by Posting Hour", fontweight="bold")
    ax.set_xlabel("Posting Hour (0-23)")
    ax.set_ylabel("Average Engagement Rate (%)")
    ax.set_xticks(range(0, 24, 2))
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "best_posting_hours.png", dpi=150)
    plt.close(fig)

    # Chart 5: Platform Performance
    plat_sorted = plat_summary.sort_values("avg_eng", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.barh(plat_sorted["platform"], plat_sorted["avg_eng"], color="#B279A2")
    ax.set_title("Average Engagement Rate & Views by Platform", fontweight="bold")
    ax.set_xlabel("Average Engagement Rate (%)")
    for bar, v in zip(bars, plat_sorted["views"]):
        ax.text(bar.get_width() + 0.06, bar.get_y() + bar.get_height() / 2, f"{bar.get_width():.2f}% ({v/1e6:.2f}M views)", va="center", fontsize=9)
    ax.set_xlim(0, plat_sorted["avg_eng"].max() * 1.32)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "by_platform.png", dpi=150)
    plt.close(fig)

    # Chart 6: Day of Week x Posting Hour Heatmap
    day_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    pivot = active.pivot_table(index="day_of_week", columns="post_hour", values="engagement_rate", aggfunc="mean").reindex(day_order)
    fig, ax = plt.subplots(figsize=(11, 4.5))
    im = ax.imshow(pivot.fillna(0).values, aspect="auto", cmap="YlGnBu")
    ax.set_yticks(range(len(day_order)))
    ax.set_yticklabels(day_order)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xticklabels(range(0, 24, 2))
    ax.set_xlabel("Posting Hour (0-23)")
    ax.set_ylabel("Day of Week")
    ax.set_title("Engagement Rate Heatmap: Day of Week vs Posting Hour", fontweight="bold")
    fig.colorbar(im, ax=ax, label="Avg Engagement Rate (%)")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "day_hour_heatmap.png", dpi=150)
    plt.close(fig)

    # Chart 7: Post Health Segments (Standard vs Viral vs Zero-View vs Deleted)
    seg_labels = ["Standard Active", "Viral Outlier", "Zero-View Active", "Deleted"]
    seg_counts = [
        int(((posts["is_deleted"] == 0) & (posts["views"] > 0) & (posts["is_viral_outlier"] == 0)).sum()),
        int(((posts["is_deleted"] == 0) & (posts["is_viral_outlier"] == 1)).sum()),
        int(((posts["is_deleted"] == 0) & (posts["views"] == 0)).sum()),
        int((posts["is_deleted"] == 1).sum()),
    ]
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.bar(seg_labels, seg_counts, color=["#4C78A8", "#F58518", "#E45756", "#7F7F7F"])
    ax.set_title("Post Health & Edge-Case Segmentation (1,500 Cleaned Posts)", fontweight="bold")
    ax.set_ylabel("Number of Posts")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 15, f"{int(bar.get_height())}", ha="center", fontsize=10, fontweight="bold")
    ax.set_ylim(0, max(seg_counts) * 1.12)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "post_health_segments.png", dpi=150)
    plt.close(fig)

    print("Analysis complete (7 charts generated).")


if __name__ == "__main__":
    main()
