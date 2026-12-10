from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "dataset"
OUTPUT_DIR = ROOT / "outputs"
VIZ_DIR = ROOT / "visualizations"
MODEL_DIR = ROOT / "models"

RAW_DATA = DATA_DIR / "Mall_Customers.csv"
CLEAN_DATA = DATA_DIR / "cleaned_customers.csv"

for folder in (OUTPUT_DIR, VIZ_DIR, MODEL_DIR):
    folder.mkdir(parents=True, exist_ok=True)

REQUIRED_COLUMNS = [
    "CustomerID", "Gender", "Age",
    "Annual Income (k$)", "Spending Score (1-100)"
]
FEATURES = ["Age", "Annual Income (k$)", "Spending Score (1-100)"]
