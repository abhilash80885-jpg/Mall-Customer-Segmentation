import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sys.path.append(str(Path(__file__).resolve().parent))
from config import RAW_DATA, CLEAN_DATA, OUTPUT_DIR, VIZ_DIR

sns.set_theme(style="whitegrid")

def make_visualizations():
    data_path = OUTPUT_DIR / "customer_segments.csv"
    if not data_path.exists():
        data_path = CLEAN_DATA if CLEAN_DATA.exists() else RAW_DATA
    df = pd.read_csv(data_path)
    VIZ_DIR.mkdir(exist_ok=True)

    for column, filename, title in [
        ("Age", "age_distribution.png", "Customer Age Distribution"),
        ("Annual Income (k$)", "income_distribution.png", "Annual Income Distribution"),
        ("Spending Score (1-100)", "spending_distribution.png", "Spending Score Distribution")
    ]:
        fig, ax = plt.subplots(figsize=(8,5))
        ax.hist(df[column].dropna(), bins=15)
        ax.set_title(title)
        ax.set_xlabel(column)
        ax.set_ylabel("Customer Count")
        fig.tight_layout()
        fig.savefig(VIZ_DIR / filename, dpi=160)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(8,6))
    if "Cluster" in df.columns:
        sns.scatterplot(data=df, x="Annual Income (k$)", y="Spending Score (1-100)",
                        hue="Cluster", s=75, ax=ax)
        ax.set_title("Customer Segments: Income vs Spending")
    else:
        sns.scatterplot(data=df, x="Annual Income (k$)", y="Spending Score (1-100)",
                        hue="Gender", s=75, ax=ax)
        ax.set_title("Income vs Spending by Gender")
    fig.tight_layout()
    fig.savefig(VIZ_DIR / "income_vs_spending.png", dpi=160)
    plt.close(fig)

    numeric = df.select_dtypes("number")
    fig, ax = plt.subplots(figsize=(8,6))
    sns.heatmap(numeric.corr(), annot=True, cmap="coolwarm", fmt=".2f", ax=ax)
    ax.set_title("Correlation Heatmap")
    fig.tight_layout()
    fig.savefig(VIZ_DIR / "correlation_heatmap.png", dpi=160)
    plt.close(fig)
    print("Visualizations saved in:", VIZ_DIR)

if __name__ == "__main__":
    make_visualizations()
