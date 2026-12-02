"""
QualityScope - Step 1: build the source dataset.

Real data  : UCI SECOM (1,567 production entities, 590 sensors, pass/fail label, timestamp)
Simulated  : line, shift, operator, SKU, supplier, units, defect types (seed fixed = reproducible)

Run:  python step1_build_dataset.py
Out :  ./data/*.csv   (ready to load into SQLite / PostgreSQL)
"""
import os
import numpy as np
import pandas as pd

SEED = 42
OUT = "data"
BASE = "https://archive.ics.uci.edu/ml/machine-learning-databases/secom/"


def load_secom():
    """Return (sensors_df, label Series[-1 pass / 1 fail], timestamp Series).
    Uses local secom.data + secom_labels.data if present (same folder), else downloads."""
    local = os.path.exists("secom.data") and os.path.exists("secom_labels.data")
    src_x = "secom.data" if local else BASE + "secom.data"
    src_l = "secom_labels.data" if local else BASE + "secom_labels.data"
    print("Reading SECOM from", "local files" if local else "the internet")
    try:
        X = pd.read_csv(src_x, sep=r"\s+", header=None)
        lab = pd.read_csv(src_l, sep=" ", header=None,
                          names=["label", "ts"], quotechar='"')
        ts = pd.to_datetime(lab["ts"], format="%d/%m/%Y %H:%M:%S")
        return X, lab["label"], ts
    except Exception as e:  # fallback: ucimlrepo package
        print("Direct download failed (", e, ") - trying ucimlrepo")
        from ucimlrepo import fetch_ucirepo
        s = fetch_ucirepo(id=179)
        X = s.data.features.reset_index(drop=True)
        y = s.data.targets.iloc[:, 0].reset_index(drop=True)
        ts = pd.Series(pd.date_range("2008-07-19", periods=len(X), freq="90min"))
        return X, y, ts


def build(X, label, ts, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(X)
    fail = (label.values == 1)

    # ---------- dimensions (simulated) ----------
    lines = ["L1", "L2", "L3", "L4"]
    shifts = ["Morning", "Evening", "Night"]
    skus = ["SKU-A", "SKU-B", "SKU-C", "SKU-D", "SKU-E"]
    suppliers = ["Supplier-A", "Supplier-B", "Supplier-C"]
    operators = [f"OP{str(i).zfill(2)}" for i in range(1, 21)]

    # planted patterns: failed batches lean to L3, Night shift, Supplier-B
    def pick(options, fail_w):
        k = len(options)
        ok_w = np.ones(k) / k
        fl_w = np.array(fail_w) / np.sum(fail_w)
        return np.where(fail, rng.choice(options, n, p=fl_w),
                        rng.choice(options, n, p=ok_w))

    line = pick(lines, [1, 1, 3, 1])
    shift = pick(shifts, [1, 1.3, 2.5])
    supplier = pick(suppliers, [1, 3, 1])
    sku = rng.choice(skus, n)
    operator = rng.choice(operators, n)
    batch_id = [f"B{str(i+1).zfill(5)}" for i in range(n)]

    # ---------- production + inspection (simulated from real label) ----------
    units = rng.integers(100, 201, n)
    defect_rate = np.where(fail, rng.uniform(0.08, 0.20, n),
                           rng.uniform(0.005, 0.03, n))
    defects = np.maximum((units * defect_rate).round().astype(int), 0)
    scrapped = (defects * rng.uniform(0.3, 0.5, n)).round().astype(int)
    reworked = defects - scrapped
    passed_first = units - scrapped - reworked

    defect_types = ["Crack", "Burr", "Misalignment", "Porosity", "Surface scratch"]
    dtype_fail = rng.choice(defect_types, n, p=[.35, .2, .15, .2, .1])
    dtype_ok = rng.choice(defect_types, n, p=[.1, .3, .25, .1, .25])
    defect_type = np.where(fail, dtype_fail, dtype_ok)

    batch_log = pd.DataFrame({
        "batch_id": batch_id, "line_id": line, "shift_id": shift,
        "operator_id": operator, "sku_id": sku, "supplier_id": supplier,
        "material_lot": [f"LOT-{s[-1]}-{rng.integers(1, 30):02d}" for s in supplier],
        "start_ts": ts.values, "units_produced": units})

    inspection = pd.DataFrame({
        "inspection_id": np.arange(1, n + 1), "batch_id": batch_id,
        "units_inspected": units, "units_passed_first_time": passed_first,
        "units_reworked": reworked, "units_scrapped": scrapped,
        "defect_type": defect_type, "defect_count": defects})

    # ---------- machine events: 4 REAL sensors most linked to fail ----------
    Xf = X.copy()
    Xf = Xf.loc[:, Xf.std() > 0].fillna(Xf.median())
    corr = Xf.corrwith(pd.Series(fail.astype(int), index=Xf.index)).abs()
    top4 = corr.sort_values(ascending=False).head(4).index.tolist()
    names = ["temperature_idx", "pressure_idx", "speed_idx", "vibration_idx"]
    machine_events = pd.DataFrame({"event_id": np.arange(1, n + 1),
                                   "batch_id": batch_id,
                                   "machine_id": [f"M-{l}" for l in line],
                                   "event_ts": ts.values})
    for nm, col in zip(names, top4):
        machine_events[nm] = Xf[col].values
    print("Real SECOM sensors used as process parameters:",
          dict(zip(names, top4)))

    # ---------- supplier material (simulated; Supplier-B worse) ----------
    lots = batch_log[["supplier_id", "material_lot"]].drop_duplicates()
    bad = lots["supplier_id"].eq("Supplier-B").values
    supplier_material = lots.assign(
        hardness=np.where(bad, rng.normal(52, 4, len(lots)), rng.normal(60, 2, len(lots))).round(1),
        moisture=np.where(bad, rng.normal(0.9, 0.2, len(lots)), rng.normal(0.4, 0.1, len(lots))).round(2),
        purity=np.where(bad, rng.normal(97.5, 0.8, len(lots)), rng.normal(99.2, 0.3, len(lots))).round(2))

    dims = {
        "dim_line": pd.DataFrame({"line_id": lines}),
        "dim_shift": pd.DataFrame({"shift_id": shifts}),
        "dim_sku": pd.DataFrame({"sku_id": skus}),
        "dim_supplier": pd.DataFrame({"supplier_id": suppliers}),
        "dim_operator": pd.DataFrame({"operator_id": operators}),
    }
    return {"batch_log": batch_log, "machine_events": machine_events,
            "inspection": inspection, "supplier_material": supplier_material, **dims}


def main():
    X, label, ts = load_secom()
    tables = build(X, label, ts)
    os.makedirs(OUT, exist_ok=True)
    for name, df in tables.items():
        df.to_csv(f"{OUT}/{name}.csv", index=False)
        print(f"{name:18s} {len(df):6d} rows -> {OUT}/{name}.csv")

    # quick sanity check of the planted patterns
    b, i = tables["batch_log"], tables["inspection"]
    m = b.merge(i, on="batch_id")
    for col in ["line_id", "shift_id", "supplier_id"]:
        g = m.groupby(col).agg(d=("defect_count", "sum"), u=("units_inspected", "sum"))
        print(f"\nDefect ppm by {col}:\n", (g.d / g.u * 1e6).round(0).to_string())


if __name__ == "__main__":
    main()
