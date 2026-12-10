import sys
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from config import RAW_DATA, CLEAN_DATA, REQUIRED_COLUMNS, OUTPUT_DIR

def clean_data(input_path=RAW_DATA, output_path=CLEAN_DATA):
    df = pd.read_csv(input_path)
    original_rows = len(df)

    # Standardize headers and tolerate common Kaggle spelling variation.
    df.columns = [str(c).strip() for c in df.columns]
    if "Genre" in df.columns and "Gender" not in df.columns:
        df = df.rename(columns={"Genre": "Gender"})

    missing_cols = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")

    df = df[REQUIRED_COLUMNS].copy()
    df["Gender"] = df["Gender"].astype("string").str.strip().str.title()
    for col in ["CustomerID", "Age", "Annual Income (k$)", "Spending Score (1-100)"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop rows without a usable unique identifier; impute numeric gaps with median.
    df = df.dropna(subset=["CustomerID"])
    numeric_cols = ["Age", "Annual Income (k$)", "Spending Score (1-100)"]
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].median())

    df["Gender"] = df["Gender"].fillna(df["Gender"].mode().iloc[0])
    df = df.drop_duplicates(subset=["CustomerID"], keep="first")

    # Plausibility validation: do not silently clip invalid values.
    invalid = (
        (df["Age"] < 0) |
        (df["Annual Income (k$)"] < 0) |
        (~df["Spending Score (1-100)"].between(1, 100))
    )
    if invalid.any():
        raise ValueError(f"{int(invalid.sum())} records contain implausible values. Review source data.")

    df["CustomerID"] = df["CustomerID"].astype(int)
    df["Age"] = df["Age"].astype(int)
    df["Annual Income (k$)"] = df["Annual Income (k$)"].astype(float)
    df["Spending Score (1-100)"] = df["Spending Score (1-100)"].astype(float)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    quality = {
        "original_rows": original_rows,
        "clean_rows": len(df),
        "rows_removed": original_rows - len(df),
        "missing_values_after_cleaning": int(df.isna().sum().sum()),
        "duplicate_customer_ids_after_cleaning": int(df["CustomerID"].duplicated().sum())
    }
    pd.DataFrame([quality]).to_csv(OUTPUT_DIR / "data_quality_report.csv", index=False)
    print("CLEANING COMPLETE")
    print(pd.Series(quality).to_string())
    print(f"Saved: {output_path}")
    return df

if __name__ == "__main__":
    clean_data()
