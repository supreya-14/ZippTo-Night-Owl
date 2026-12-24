"""
01b_inspect_edge_cases.py
Deep check of subtle data traps and edge cases before finalizing cleaning rules.
"""
from pathlib import Path
import pandas as pd
import numpy as np

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

def main():
    orders = pd.read_csv(
        RAW_DIR / "orders.csv",
        dtype={
            "order_id": str, "customer_id": str, "store_id": str, "rider_id": str,
            "city": str, "created_at": str, "source_system": str, "status": str, "promo_code": str
        }
    )
    stores = pd.read_csv(RAW_DIR / "stores.csv")
    exp = pd.read_csv(RAW_DIR / "experiment_assignment.csv")

    # Convert timestamps to IST
    has_z = orders["created_at"].str.endswith("Z", na=False)
    orders["created_at_ist"] = pd.Series(pd.NaT, index=orders.index, dtype="datetime64[ns]")
    orders.loc[has_z, "created_at_ist"] = (
        pd.to_datetime(orders.loc[has_z, "created_at"], utc=True)
        .dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
    )
    orders.loc[~has_z, "created_at_ist"] = pd.to_datetime(orders.loc[~has_z, "created_at"])

    # Clean city using map
    city_map = {
        "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
        "mumbai": "Mumbai", "bombay": "Mumbai",
        "gurugram": "Gurugram", "gurgaon": "Gurugram",
        "hyderabad": "Hyderabad", "hyd": "Hyderabad",
    }
    orders["city_clean"] = orders["city"].str.strip().str.lower().map(city_map)
    print("Unmapped cities:", orders["city_clean"].isna().sum())

    # 1. Verify ALL duplicate order_id pairs have identical canonical fields
    print("\n1. DUPLICATE ORDER_ID CONSISTENCY CHECK:")
    dup_groups = orders[orders.duplicated("order_id", keep=False)]
    canon_cols = ["order_id", "customer_id", "store_id", "rider_id", "city_clean",
                  "created_at_ist", "status", "gmv", "discount", "delivery_fee",
                  "promo_code", "promised_minutes", "delivered_minutes", "is_test"]
    nunique_per_id = dup_groups.groupby("order_id")[canon_cols].nunique(dropna=False)
    inconsistent_ids = nunique_per_id[(nunique_per_id > 1).any(axis=1)]
    print(f"Total duplicated order_ids: {dup_groups['order_id'].nunique():,}")
    print(f"Extra rows (len - nunique): {len(dup_groups) - dup_groups['order_id'].nunique():,}")
    print(f"Duplicate order_ids with ANY canonical field mismatch: {len(inconsistent_ids):,}")
    if len(inconsistent_ids) > 0:
        print(inconsistent_ids.head(10))

    # Breakdown of 3,702 duplicates: test vs non-test, by status
    dups_non_test = orders[~orders["is_test"]].duplicated("order_id").sum()
    dups_test = orders[orders["is_test"]].duplicated("order_id").sum()
    print(f"Duplicates inside non-test rows: {dups_non_test:,} | inside test rows: {dups_test:,} | sum: {dups_non_test + dups_test:,}")

    # Check exact dup count after canonicalizing city and timestamp
    print(f"Dup order_ids that appear 2 times vs 3+ times:")
    print(orders["order_id"].value_counts().value_counts().to_dict())

    # 2. Check discount > gmv
    print("\n2. DISCOUNT > GMV CHECK:")
    d_gt_g = orders[(orders["status"] != "REFUNDED") & (orders["discount"] > orders["gmv"])]
    print(f"Non-refund rows with discount > gmv: {len(d_gt_g):,}")
    print("By is_test:", d_gt_g["is_test"].value_counts().to_dict())
    if (~d_gt_g["is_test"]).sum() > 0:
        print("Non-test sample:")
        print(d_gt_g[~d_gt_g["is_test"]].head(5).to_string())

    # Check non-test discount/gmv ratio by promo_code
    clean_raw = orders[(~orders["is_test"]) & (orders["status"] == "DELIVERED")].drop_duplicates("order_id").copy()
    print("\n3. PROMO CODE CHECK (clean delivered):")
    clean_raw["disc_pct"] = clean_raw["discount"] / clean_raw["gmv"]
    print(clean_raw.groupby("promo_code", dropna=False)[["gmv", "discount", "disc_pct"]].agg(["count", "min", "median", "max"]).to_string())

    # 4. Date & Hour distribution for night orders
    print("\n4. NIGHT ORDERS (00:00 - 04:00 IST) DATE RANGE CHECK:")
    clean_raw["hour"] = clean_raw["created_at_ist"].dt.hour
    clean_raw["date"] = clean_raw["created_at_ist"].dt.date
    clean_raw["is_night"] = clean_raw["hour"] < 4
    night_all = clean_raw[clean_raw["is_night"]]
    print(f"All-time night delivered orders: {len(night_all):,}")
    print(f"Min night date: {night_all['date'].min()} | Max night date: {night_all['date'].max()}")
    print("Night orders by date (first 5 and last 5):")
    nd = night_all.groupby("date").size()
    print(nd.head(5).to_string())
    print("...")
    print(nd.tail(5).to_string())
    print(f"Unique calendar dates with night orders: {len(nd)}")
    # Check dates around launch
    print("\nAll orders around 2026-09-28 and 2026-11-23:")
    print(clean_raw[clean_raw["date"].astype(str).isin(["2026-09-27", "2026-09-28", "2026-09-29", "2026-11-22", "2026-11-23"])].groupby(["date", "is_night"]).size().to_string())
    print("\nLast date hour breakdown (2026-11-23):")
    print(clean_raw[clean_raw["date"].astype(str) == "2026-11-23"]["hour"].value_counts().sort_index().to_string())
    print("\nFirst date hour breakdown (2026-08-03):")
    print(clean_raw[clean_raw["date"].astype(str) == "2026-08-03"]["hour"].value_counts().sort_index().to_string())

    # Check exact calendar nights since launch
    all_dates_since_launch = pd.date_range("2026-09-28", "2026-11-23", freq="D").date
    print(f"\nCalendar dates 2026-09-28 to 2026-11-22 inclusive: {len(all_dates_since_launch)-1}")
    print(f"Calendar dates 2026-09-28 to 2026-11-23 inclusive: {len(all_dates_since_launch)}")
    # Check if 2026-09-28 00:00-04:00 exists
    print(f"Orders on 2026-09-28 00-04: {((clean_raw['date'].astype(str)=='2026-09-28') & clean_raw['is_night']).sum()}")
    print(f"Orders on 2026-11-23 00-04: {((clean_raw['date'].astype(str)=='2026-11-23') & clean_raw['is_night']).sum()}")

    # Check night_enabled stores for night orders
    print("\n5. STORE NIGHT_ENABLED CHECK:")
    clean_raw = clean_raw.merge(stores[["store_id", "night_enabled"]], on="store_id", how="left")
    print(pd.crosstab(clean_raw["is_night"], clean_raw["night_enabled"], margins=True).to_string())

    # Check night store-nights with ZERO orders
    since = clean_raw[clean_raw["created_at_ist"] >= "2026-09-28"]
    night_since = since[since["is_night"]]
    night_stores = stores[stores["night_enabled"]]["store_id"].tolist()
    print(f"\nNight-enabled stores count: {len(night_stores)}")
    for d in sorted(night_since["date"].unique()):
        cnt = len(night_since[night_since["date"] == d])
        if cnt < 10:
            print(f"   Low order night {d}: {cnt} orders")
    # Count store-nights with 0 orders
    sn_counts = night_since.groupby(["store_id", "date"]).size()
    active_dates = sorted(night_since["date"].unique())
    full_idx = pd.MultiIndex.from_product([night_stores, active_dates], names=["store_id", "date"])
    sn_full = sn_counts.reindex(full_idx, fill_value=0)
    print(f"Total store-nights (16 stores x {len(active_dates)} active dates): {len(sn_full)}")
    print(f"Store-nights with ZERO orders: {(sn_full == 0).sum()}")
    print("Zero-order store-nights by city:")
    sn_df = sn_full.reset_index(name="orders").merge(stores, on="store_id")
    print(sn_df[sn_df["orders"] == 0].groupby("city").size().to_string())
    print("Store-nights order stats by city:")
    print(sn_df.groupby("city")["orders"].agg(["count", "sum", "mean", "min", "max"]).to_string())

    # 6. Check refund timing vs original order timing
    print("\n6. REFUND TIMING & ORDER DATE CHECK:")
    refunds = orders[(~orders["is_test"]) & (orders["status"] == "REFUNDED")].drop_duplicates("order_id").copy()
    refunds["base_order_id"] = refunds["order_id"].str.replace(r"-R$", "", regex=True)
    m = refunds.merge(clean_raw[["order_id", "created_at_ist", "is_night", "city_clean"]], left_on="base_order_id", right_on="order_id", suffixes=("_ref", "_orig"))
    diff_sec = (m["created_at_ist_ref"] - m["created_at_ist_orig"]).dt.total_seconds()
    print(f"Refund - original timestamp (seconds): min={diff_sec.min()}, max={diff_sec.max()}, pct zero={(diff_sec==0).mean():.2%}")
    print(f"Original vs refund city mismatch: {(m['city_clean_ref'] != m['city_clean_orig']).sum()}")
    print(f"Original placed since launch vs refund timestamp since launch mismatch: {((m['created_at_ist_orig'] >= '2026-09-28') != (m['created_at_ist_ref'] >= '2026-09-28')).sum()}")
    print(f"Original night vs refund night mismatch: {((m['created_at_ist_orig'].dt.hour < 4) != (m['created_at_ist_ref'].dt.hour < 4)).sum()}")

    # 7. Check hour 4 boundary (is 04:00:00 included in night or day?)
    print("\n7. HOUR BOUNDARIES:")
    print("Orders with exact 00:00:00 IST:", ((clean_raw["created_at_ist"].dt.hour == 0) & (clean_raw["created_at_ist"].dt.minute == 0) & (clean_raw["created_at_ist"].dt.second == 0)).sum())
    print("Orders with exact 04:00:00 IST:", ((clean_raw["created_at_ist"].dt.hour == 4) & (clean_raw["created_at_ist"].dt.minute == 0) & (clean_raw["created_at_ist"].dt.second == 0)).sum())
    print("Orders by hour (all 16 weeks delivered):")
    print(clean_raw.groupby("hour").size().to_string())

    # 8. Check week numbering
    print("\n8. WEEK BOUNDARIES (from 2026-08-03 00:00 IST):")
    clean_raw["week"] = ((clean_raw["created_at_ist"] - pd.Timestamp("2026-08-03")).dt.days // 7) + 1
    print(clean_raw.groupby(["week", "is_night"]).size().unstack(fill_value=0).to_string())

    # 9. Check experiment group delivery fees (night vs day)
    print("\n9. EXPERIMENT DELIVERY FEE CHECK (since launch):")
    since_exp = since.merge(exp, on="customer_id", how="left")
    print(pd.crosstab([since_exp["is_night"], since_exp["experiment_group"]], since_exp["delivery_fee"], margins=True).to_string())

    # 10. Check cancelled orders for experiment/data quality
    print("\n10. CANCELLED ORDERS SUMMARY:")
    canc = orders[(~orders["is_test"]) & (orders["status"] == "CANCELLED")].drop_duplicates("order_id").copy()
    print(f"Unique non-test cancelled orders: {len(canc):,}")
    print(f"Cancelled orders by hour < 4: {(canc['created_at_ist'].dt.hour < 4).value_counts().to_dict()}")
    canc_since = canc[canc["created_at_ist"] >= "2026-09-28"].merge(exp, on="customer_id", how="left")
    print("Cancelled since launch by is_night & experiment_group:")
    print(pd.crosstab(canc_since["created_at_ist"].dt.hour < 4, canc_since["experiment_group"]).to_string())

if __name__ == "__main__":
    main()
