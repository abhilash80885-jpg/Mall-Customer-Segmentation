import sys
from pathlib import Path
import pandas as pd
import joblib
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

sys.path.append(str(Path(__file__).resolve().parent))
from config import CLEAN_DATA, RAW_DATA, FEATURES, OUTPUT_DIR, MODEL_DIR

def train_clustering():
    path = CLEAN_DATA if CLEAN_DATA.exists() else RAW_DATA
    df = pd.read_csv(path)
    X = df[FEATURES].copy()

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Evaluate a range of k values; silhouette score helps complement elbow inertia.
    evaluations = []
    max_k = min(10, len(df) - 1)
    for k in range(2, max_k + 1):
        model = KMeans(n_clusters=k, random_state=42, n_init=20)
        labels = model.fit_predict(X_scaled)
        evaluations.append({
            "k": k,
            "inertia": model.inertia_,
            "silhouette": silhouette_score(X_scaled, labels),
            "davies_bouldin": davies_bouldin_score(X_scaled, labels),
            "calinski_harabasz": calinski_harabasz_score(X_scaled, labels)
        })
    eval_df = pd.DataFrame(evaluations)
    eval_df.to_csv(OUTPUT_DIR / "cluster_evaluation.csv", index=False)

    # k=5 is the conventional baseline for this teaching dataset.
    # Review evaluation metrics and business interpretability before final deployment.
    chosen_k = 5
    final_model = KMeans(n_clusters=chosen_k, random_state=42, n_init=20)
    df["Cluster"] = final_model.fit_predict(X_scaled)

    # Profile clusters using original, interpretable units.
    summary = df.groupby("Cluster").agg(
        Customer_Count=("CustomerID","count"),
        Average_Age=("Age","mean"),
        Average_Income_k=("Annual Income (k$)","mean"),
        Average_Spending=("Spending Score (1-100)","mean")
    ).round(2)
    summary["Customer_Share_Pct"] = (summary["Customer_Count"] / len(df) * 100).round(2)
    summary.to_csv(OUTPUT_DIR / "cluster_profiles.csv")

    df.to_csv(OUTPUT_DIR / "customer_segments.csv", index=False)
    joblib.dump({"model": final_model, "scaler": scaler, "features": FEATURES},
                MODEL_DIR / "mall_customer_kmeans.joblib")
    print("Chosen baseline k:", chosen_k)
    print("\nEvaluation:\n", eval_df.to_string(index=False))
    print("\nCluster profiles:\n", summary)
    print("\nSaved outputs/customer_segments.csv and models/mall_customer_kmeans.joblib")
    return df, eval_df, summary

if __name__ == "__main__":
    train_clustering()
