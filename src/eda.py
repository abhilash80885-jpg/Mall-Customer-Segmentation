import sys
from pathlib import Path
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent))
from config import CLEAN_DATA, RAW_DATA, OUTPUT_DIR

def run_eda():
    path = CLEAN_DATA if CLEAN_DATA.exists() else RAW_DATA
    df = pd.read_csv(path)
    OUTPUT_DIR.mkdir(exist_ok=True)
    df.describe(include="all").to_csv(OUTPUT_DIR / "descriptive_statistics.csv")
    df.groupby("Gender").agg(
        customers=("CustomerID","count"),
        average_age=("Age","mean"),
        average_income=("Annual Income (k$)","mean"),
        average_spending=("Spending Score (1-100)","mean")
    ).round(2).to_csv(OUTPUT_DIR / "gender_summary.csv")
    corr = df.select_dtypes("number").corr()
    corr.to_csv(OUTPUT_DIR / "correlation_matrix.csv")
    print("Dataset shape:", df.shape)
    print("\nMissing values:\n", df.isna().sum())
    print("\nDescriptive statistics:\n", df.describe(include="all"))
    print("\nGender summary:\n", df.groupby("Gender").size())
    return df

if __name__ == "__main__":
    run_eda()
