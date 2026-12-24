"""
01_inspect_raw_data.py
Deep exploratory audit of all raw ZippTo Night Owl v1.1 dataset files.
Never modifies raw data.
"""

from pathlib import Path
import json
import pandas as pd
import numpy as np

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

def main():
    print("=" * 80)
    print("ZIPPTO NIGHT OWL RAW DATA INSPECTION")
    print("=" * 80)

    # 1. File listing
    print("\n1. FILES IN data/raw/:")
    for p in sorted(RAW_DIR.iterdir()):
        print(f"   - {p.name:30s} ({p.stat().st_size:,} bytes)")

    # 2. Load files
    orders = pd.read_csv(RAW_DIR / "orders.csv", dtype={"order_id": str, "customer_id": str, "store_id": str, "rider_id": str, "city": str, "created_at": str, "source_system": str, "status": str, "promo_code": str})
    customers = pd.read_csv(RAW_DIR / "customers.csv")
    stores = pd.read_csv(RAW_DIR / "stores.csv")
    riders = pd.read_csv(RAW_DIR / "riders.csv")
    exp = pd.read_csv(RAW_DIR / "experiment_assignment.csv")
    rider_costs = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")
    with open(RAW_DIR / "cost_sheet.json", "r", encoding="utf-8") as f:
        cost_sheet = json.load(f)

    # 3. Shapes & columns
    print("\n2. SHAPES AND COLUMNS:")
    for name, df in [
        ("orders", orders),
        ("customers", customers),
        ("stores", stores),
        ("riders", riders),
        ("experiment_assignment", exp),
        ("cost_rider_by_hour", rider_costs),
    ]:
        print(f"\n   [{name}] shape = {df.shape}")
        print(f"   columns = {list(df.columns)}")
        print(f"   nulls   = {df.isna().sum()[df.isna().sum() > 0].to_dict()}")
        print(f"   exact dup rows = {df.duplicated().sum()}")

    print("\n   [cost_sheet.json]")
    print(f"   {json.dumps(cost_sheet, indent=2)}")

    # 4. Orders deep dive
    print("\n" + "=" * 80)
    print("3. ORDERS.CSV DEEP DIVE")
    print("=" * 80)
    print(f"Total raw rows: {len(orders):,}")
    print(f"Unique order_id: {orders['order_id'].nunique():,}")
    print(f"Exact duplicate rows (all columns): {orders.duplicated().sum():,}")
    print(f"Duplicate order_id rows (keep='first'): {orders.duplicated(subset=['order_id']).sum():,}")

    # Check if duplicate order_ids have identical content or differences
    dup_ids = orders[orders.duplicated(subset=["order_id"], keep=False)]["order_id"]
    print(f"Total rows sharing a duplicated order_id: {len(dup_ids):,}")
    if len(dup_ids) > 0:
        dup_df = orders[orders["order_id"].isin(dup_ids.unique())].sort_values("order_id")
        exact_dup_pairs = dup_df.duplicated(keep=False).sum()
        print(f"Of those, rows that are EXACT full-row duplicates: {exact_dup_pairs:,}")
        diff_mask = len(dup_ids) - exact_dup_pairs
        print(f"Rows with duplicate order_id but DIFFERENT values in other columns: {diff_mask:,}")
        if diff_mask > 0:
            non_exact = dup_df[~dup_df.duplicated(keep=False)]
            print("Sample non-exact duplicate order_ids:")
            print(non_exact.head(10).to_string())

    # Check dtypes & unique values of categorical cols
    print("\n--- source_system value counts ---")
    print(orders["source_system"].value_counts(dropna=False).to_string())

    print("\n--- status value counts ---")
    print(orders["status"].value_counts(dropna=False).to_string())

    print("\n--- is_test value counts ---")
    print(orders["is_test"].value_counts(dropna=False).to_string())

    print("\n--- city raw value counts (repr) ---")
    for val, cnt in orders["city"].value_counts(dropna=False).items():
        print(f"   {repr(val):25s}: {cnt:,}")

    print("\n--- promo_code value counts ---")
    print(orders["promo_code"].value_counts(dropna=False).to_string())

    # Check timestamps format & source_system
    print("\n--- timestamp format analysis ---")
    has_z = orders["created_at"].str.endswith("Z", na=False)
    has_t = orders["created_at"].str.contains("T", na=False)
    has_plus = orders["created_at"].str.contains(r"\+", regex=True, na=False)
    has_minus_tz = orders["created_at"].str.contains(r"\d{2}:\d{2}:\d{2}-", regex=True, na=False)
    print(f"Ends with 'Z': {has_z.sum():,}")
    print(f"Contains 'T': {has_t.sum():,}")
    print(f"Contains '+': {has_plus.sum():,}")
    print(f"Contains trailing '-HH:MM': {has_minus_tz.sum():,}")
    print("\nCross-tab: source_system vs ends_with_Z:")
    print(pd.crosstab(orders["source_system"].fillna("NULL"), has_z, margins=True).to_string())

    print("\nSample timestamps per source_system:")
    for src, grp in orders.groupby("source_system", dropna=False):
        print(f"   {src}: {grp['created_at'].head(5).tolist()}")

    # Check duplicate order_ids by source_system / status / is_test
    dups_only = orders[orders.duplicated(subset=["order_id"], keep="first")]
    print("\n--- duplicated order_id breakdown by status ---")
    print(dups_only["status"].value_counts(dropna=False).to_string())
    print("\n--- duplicated order_id breakdown by is_test ---")
    print(dups_only["is_test"].value_counts(dropna=False).to_string())
    print("\n--- duplicated order_id breakdown by source_system ---")
    print(dups_only["source_system"].value_counts(dropna=False).to_string())

    # Check test orders breakdown
    print("\n--- is_test == True breakdown by status ---")
    print(orders[orders["is_test"] == True]["status"].value_counts(dropna=False).to_string())
    print("Sample test orders:")
    print(orders[orders["is_test"] == True].head(5).to_string())
    # Check for hidden test orders (e.g. customer_id / order_id / store_id / promo)
    for col in ["order_id", "customer_id", "store_id", "rider_id"]:
        test_like = orders[col].str.contains("test|TEST|Test|QA|DEMO|demo", na=False).sum()
        if test_like > 0:
            print(f"   Hidden test-like pattern in {col}: {test_like:,}")
            print(orders[orders[col].str.contains("test|TEST|Test|QA|DEMO|demo", na=False)].head(5).to_string())

    # Check customer_id / store_id / rider_id referential integrity
    print("\n--- Referential Integrity ---")
    missing_cust = ~orders["customer_id"].isin(customers["customer_id"])
    missing_store = ~orders["store_id"].isin(stores["store_id"])
    missing_rider = ~orders["rider_id"].isin(riders["rider_id"])
    print(f"Orders with customer_id not in customers.csv: {missing_cust.sum():,}")
    if missing_cust.sum() > 0:
        print("   Unique missing customer_ids (sample):", orders.loc[missing_cust, "customer_id"].unique()[:10])
        print("   Cross-tab missing_cust vs is_test:", pd.crosstab(missing_cust, orders["is_test"]).to_dict())
    print(f"Orders with store_id not in stores.csv: {missing_store.sum():,}")
    print(f"Orders with rider_id not in riders.csv: {missing_rider.sum():,}")

    # Check store_id city vs order city (cleaned)
    print("\n--- Store city vs cleaned order city ---")
    city_map = stores.set_index("store_id")["city"].to_dict()
    orders_city_norm = orders["city"].str.strip().str.lower()
    store_city_norm = orders["store_id"].map(city_map).str.strip().str.lower()
    city_mismatch = orders_city_norm != store_city_norm
    print(f"Orders where raw city (trimmed/lower) != store's city: {city_mismatch.sum():,}")
    if city_mismatch.sum() > 0:
        print(pd.crosstab(orders.loc[city_mismatch, "city"], orders.loc[city_mismatch, "store_id"].map(city_map)).to_string())

    # Check numeric distributions
    print("\n--- Numeric summary (raw orders) ---")
    num_cols = ["gmv", "discount", "delivery_fee", "promised_minutes", "delivered_minutes"]
    print(orders[num_cols].describe().to_string())

    print("\n--- Numeric checks by status ---")
    for st, grp in orders.groupby("status", dropna=False):
        print(f"\n   Status = {st} (rows={len(grp):,}):")
        print(f"      gmv min/max: {grp['gmv'].min()} / {grp['gmv'].max()} | neg gmv: {(grp['gmv'] < 0).sum():,} | zero gmv: {(grp['gmv'] == 0).sum():,}")
        print(f"      discount min/max: {grp['discount'].min()} / {grp['discount'].max()} | > gmv: {(grp['discount'] > grp['gmv']).sum():,}")
        print(f"      delivery_fee unique: {sorted(grp['delivery_fee'].dropna().unique().tolist())}")
        print(f"      promised_minutes unique: {sorted(grp['promised_minutes'].dropna().unique().tolist())}")
        print(f"      delivered_minutes nulls: {grp['delivered_minutes'].isna().sum():,} | min/max: {grp['delivered_minutes'].min()} / {grp['delivered_minutes'].max()}")

    # Check refund order_id linkage
    print("\n--- Refund linkage ---")
    refunds = orders[orders["status"] == "REFUNDED"].copy()
    print(f"Total raw REFUNDED rows: {len(refunds):,}")
    print(f"Refund order_ids ending with '-R': {refunds['order_id'].str.endswith('-R').sum():,}")
    base_ids = refunds["order_id"].str.replace(r"-R$", "", regex=True)
    deliv_ids = set(orders.loc[orders["status"] == "DELIVERED", "order_id"])
    cancel_ids = set(orders.loc[orders["status"] == "CANCELLED", "order_id"])
    print(f"Refund base_order_id found in DELIVERED: {base_ids.isin(deliv_ids).sum():,}")
    print(f"Refund base_order_id found in CANCELLED: {base_ids.isin(cancel_ids).sum():,}")
    print(f"Refund base_order_id orphan (neither): {(~base_ids.isin(deliv_ids) & ~base_ids.isin(cancel_ids)).sum():,}")
    # Duplicate refund order_ids
    print(f"Duplicate refund order_ids: {refunds.duplicated(subset=['order_id']).sum():,}")
    print(f"Duplicate refund rows (exact): {refunds.duplicated().sum():,}")
    # Check partial vs full refunds
    deliv_gmv = orders[orders["status"] == "DELIVERED"].drop_duplicates("order_id").set_index("order_id")["gmv"]
    refunds_dedup = refunds.drop_duplicates("order_id").copy()
    refunds_dedup["base_id"] = refunds_dedup["order_id"].str.replace(r"-R$", "", regex=True)
    refunds_dedup["orig_gmv"] = refunds_dedup["base_id"].map(deliv_gmv)
    refunds_dedup["ratio"] = (-refunds_dedup["gmv"]) / refunds_dedup["orig_gmv"]
    print(f"Refund |gmv| / orig_gmv min/median/max: {refunds_dedup['ratio'].min():.4f} / {refunds_dedup['ratio'].median():.4f} / {refunds_dedup['ratio'].max():.4f}")
    print(f"Refund |gmv| == orig_gmv (within 0.01): {(refunds_dedup['ratio'].sub(1).abs() < 0.001).sum():,}")
    print(f"Refund |gmv| < orig_gmv (partial): {(refunds_dedup['ratio'] < 0.999).sum():,}")
    print(f"Refund |gmv| > orig_gmv: {(refunds_dedup['ratio'] > 1.001).sum():,}")
    print("Check refund discount / delivery_fee:")
    print(f"   non-zero discount in refunds: {(refunds['discount'] != 0).sum():,}")
    print(f"   non-zero delivery_fee in refunds: {(refunds['delivery_fee'] != 0).sum():,}")

    # Check non-delivered order_ids
    print("\n--- Order IDs & formats ---")
    print("Sample non-'O...' order_ids:", orders[~orders["order_id"].str.match(r"^O\d+(-R)?$", na=False)]["order_id"].head(20).tolist())
    print("Count non-'O\\d+(-R)?' order_ids:", (~orders["order_id"].str.match(r"^O\d+(-R)?$", na=False)).sum())

    # Check customers & experiment_assignment
    print("\n" + "=" * 80)
    print("4. CUSTOMERS & EXPERIMENT_ASSIGNMENT INSPECTION")
    print("=" * 80)
    print(f"customers unique id: {customers['customer_id'].nunique():,} / {len(customers):,}")
    print("customers city counts:")
    print(customers["city"].value_counts(dropna=False).to_string())
    print(f"customers signup_date min/max: {customers['signup_date'].min()} / {customers['signup_date'].max()}")

    print(f"\nexperiment unique customer_id: {exp['customer_id'].nunique():,} / {len(exp):,}")
    print("experiment_group counts:")
    print(exp["experiment_group"].value_counts(dropna=False).to_string())
    print("assigned_at counts:")
    print(exp["assigned_at"].value_counts(dropna=False).to_string())
    print("customers in exp but not customers.csv:", (~exp["customer_id"].isin(customers["customer_id"])).sum())
    print("customers in customers.csv but not exp:", (~customers["customer_id"].isin(exp["customer_id"])).sum())

    # Check riders
    print("\n5. RIDERS INSPECTION:")
    print(f"riders unique: {riders['rider_id'].nunique():,} / {len(riders):,}")
    print(riders["city"].value_counts(dropna=False).to_string())

    # Check timestamp ranges after parsing to IST
    print("\n" + "=" * 80)
    print("6. TIMESTAMP PARSING & DATE RANGE (CONVERTED TO IST)")
    print("=" * 80)
    is_utc = orders["source_system"] == "legacy_pos"
    print(f"Rows with source_system == 'legacy_pos': {is_utc.sum():,}")
    print(f"Rows ending with 'Z': {has_z.sum():,}")
    print(f"Mismatch between legacy_pos and ends_with_Z: {(is_utc != has_z).sum():,}")

    # Parse timestamps properly
    utc_ts = pd.to_datetime(orders.loc[has_z, "created_at"], utc=True, errors="coerce")
    ist_from_utc = utc_ts.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    ist_ts = pd.to_datetime(orders.loc[~has_z, "created_at"], errors="coerce")
    print(f"Unparseable UTC timestamps: {utc_ts.isna().sum():,}")
    print(f"Unparseable IST timestamps: {ist_ts.isna().sum():,}")

    orders_ts = pd.Series(pd.NaT, index=orders.index, dtype="datetime64[ns]")
    orders_ts.loc[has_z] = ist_from_utc
    orders_ts.loc[~has_z] = ist_ts
    print(f"Overall IST min timestamp: {orders_ts.min()}")
    print(f"Overall IST max timestamp: {orders_ts.max()}")
    print(f"Span in days: {(orders_ts.max() - orders_ts.min()).days + 1}")

    # Check hour distribution for legacy_pos (UTC vs IST) vs app (IST)
    print("\nHour distribution (raw hour before conversion vs converted IST hour):")
    utc_raw_hour = utc_ts.dt.hour.value_counts().sort_index()
    utc_ist_hour = ist_from_utc.dt.hour.value_counts().sort_index()
    print(f"   legacy_pos raw UTC orders in 00-03h: {utc_raw_hour.loc[utc_raw_hour.index < 4].sum():,}")
    print(f"   legacy_pos converted IST orders in 00-03h: {utc_ist_hour.loc[utc_ist_hour.index < 4].sum():,}")

if __name__ == "__main__":
    main()
