"""Automated pipeline validation tests saved to reports/test_results.csv."""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "clean"
SQL_RESULTS_DIR = ROOT / "reports" / "sql_results"
REPORTS_DIR = ROOT / "reports"


def main() -> None:
    creators = pd.read_csv(CLEAN_DIR / "dim_creator.csv")
    content_types = pd.read_csv(CLEAN_DIR / "dim_content_type.csv")
    dates = pd.read_csv(CLEAN_DIR / "dim_date.csv")
    posts = pd.read_csv(CLEAN_DIR / "fact_posts.csv")
    sql_kpis = pd.read_csv(SQL_RESULTS_DIR / "q1_overall_kpis.csv")
    sample_10 = pd.read_csv(REPORTS_DIR / "sample_10_posts_verification.csv")

    results = []

    def record(name: str, passed: bool, details: str) -> None:
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {name}: {details}")
        results.append({"test_case": name, "status": status, "details": details})

    dups = int(creators["creator_id"].duplicated().sum() + content_types["content_type_id"].duplicated().sum() + dates["date_id"].duplicated().sum() + posts["post_id"].duplicated().sum())
    record("no_duplicate_keys", dups == 0, f"Duplicate PKs = {dups}")

    nulls = int(creators.isna().sum().sum() + content_types.isna().sum().sum() + dates.isna().sum().sum() + posts.isna().sum().sum())
    record("no_missing_required_fields", nulls == 0, f"Null cells = {nulls}")

    bad_ranges = int((posts["views"] < 0).sum() + (posts["likes"] < 0).sum() + (~posts["post_hour"].between(0, 23)).sum() + (posts["engagement_rate"] < 0).sum())
    record("valid_value_ranges", bad_ranges == 0, f"Out-of-range values = {bad_ranges}")

    active = posts[posts["is_deleted"] == 0]
    py_views = int(active["views"].sum())
    py_eng = int((active["likes"] + active["comments"] + active["shares"] + active["saves"]).sum())
    sql_views = int(sql_kpis.loc[0, "total_views"])
    sql_eng = int(sql_kpis.loc[0, "total_engagements"])
    record("python_equals_sql_totals", py_views == sql_views and py_eng == sql_eng, f"Views={py_views}/{sql_views}, Eng={py_eng}/{sql_eng}")

    orphans = int((~posts["creator_id"].isin(creators["creator_id"])).sum() + (~posts["content_type_id"].isin(content_types["content_type_id"])).sum() + (~posts["date_id"].isin(dates["date_id"])).sum())
    record("referential_integrity", orphans == 0, f"Orphan FKs = {orphans}")

    max_diff = float((sample_10["engagement_rate"] - sample_10["recomputed_engagement_rate"]).abs().max())
    record("sample_10_posts_engagement_rate", len(sample_10) == 10 and max_diff < 1e-4, f"Verified {len(sample_10)} posts; max diff = {max_diff:.6f}")

    pd.DataFrame(results).to_csv(REPORTS_DIR / "test_results.csv", index=False)
    if any(r["status"] == "FAIL" for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
