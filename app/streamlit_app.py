"""Interactive Streamlit dashboard for Social Media Engagement Analysis."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "clean"

st.set_page_config(page_title="Social Media Engagement Dashboard", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    posts = pd.read_csv(CLEAN_DIR / "fact_posts.csv")
    creators = pd.read_csv(CLEAN_DIR / "dim_creator.csv")
    content_types = pd.read_csv(CLEAN_DIR / "dim_content_type.csv")
    dates = pd.read_csv(CLEAN_DIR / "dim_date.csv")

    df = (
        posts.merge(creators, on="creator_id", how="left")
        .merge(content_types, on="content_type_id", how="left")
        .merge(dates, on="date_id", how="left")
    )
    df["total_engagements"] = df["likes"] + df["comments"] + df["shares"] + df["saves"]
    return df


def main() -> None:
    st.title("Social Media Engagement Analysis Dashboard")
    st.caption("Data Source: Cleaned star-schema tables in data/clean/fact_posts.csv (synthetic 2025 dataset, seed=42)")

    df = load_data()

    st.sidebar.header("Filters")
    regions = sorted(df["region"].unique().tolist())
    platforms = sorted(df["platform"].unique().tolist())
    content_types = sorted(df["content_type"].unique().tolist())
    months = df[["month", "month_name"]].drop_duplicates().sort_values("month")["month_name"].tolist()

    sel_regions = st.sidebar.multiselect("Region", regions, default=regions)
    sel_platforms = st.sidebar.multiselect("Platform", platforms, default=platforms)
    sel_types = st.sidebar.multiselect("Content Type", content_types, default=content_types)
    sel_months = st.sidebar.multiselect("Month", months, default=months)
    include_outliers = st.sidebar.checkbox("Include Viral Outliers", value=True)
    include_deleted = st.sidebar.checkbox("Include Deleted Posts", value=False)

    filtered = df[
        df["region"].isin(sel_regions)
        & df["platform"].isin(sel_platforms)
        & df["content_type"].isin(sel_types)
        & df["month_name"].isin(sel_months)
    ]
    if not include_outliers:
        filtered = filtered[filtered["is_viral_outlier"] == 0]
    if not include_deleted:
        filtered = filtered[filtered["is_deleted"] == 0]

    col1, col2, col3, col4 = st.columns(4)
    total_posts = len(filtered)
    total_views = int(filtered["views"].sum())
    total_eng = int(filtered["total_engagements"].sum())
    avg_eng = float(filtered["engagement_rate"].mean()) if total_posts > 0 else 0.0

    col1.metric("Filtered Posts", f"{total_posts:,}")
    col2.metric("Total Views", f"{total_views:,}")
    col3.metric("Total Engagements", f"{total_eng:,}")
    col4.metric("Avg Engagement Rate", f"{avg_eng:.2f}%")

    if filtered.empty:
        st.warning("No posts match the selected filters.")
        return

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Monthly Views Trend")
        monthly = filtered.groupby(["month", "month_name"], as_index=False)["views"].sum().sort_values("month")
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(monthly["month_name"], monthly["views"] / 1_000_000, color="#4C78A8")
        ax.set_xlabel("Month")
        ax.set_ylabel("Views (Millions)")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with c2:
        st.subheader("Avg Engagement Rate by Content Type")
        ct_df = filtered.groupby("content_type", as_index=False)["engagement_rate"].mean().sort_values("engagement_rate", ascending=True)
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.barh(ct_df["content_type"], ct_df["engagement_rate"], color="#E45756")
        ax.set_xlabel("Avg Engagement Rate (%)")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    st.subheader("Avg Engagement Rate by Posting Hour")
    hr_df = filtered.groupby("post_hour", as_index=False)["engagement_rate"].mean().sort_values("post_hour")
    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.plot(hr_df["post_hour"], hr_df["engagement_rate"], marker="o", color="#54A24B")
    ax.set_xlabel("Posting Hour (0-23)")
    ax.set_ylabel("Avg Engagement Rate (%)")
    ax.set_xticks(range(0, 24, 2))
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


if __name__ == "__main__":
    main()
