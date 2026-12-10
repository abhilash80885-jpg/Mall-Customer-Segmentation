# Mall Customer Segmentation – Advanced Data Analytics Project

**Stack:** Python, Pandas, Scikit-learn, SQL (SQLite-compatible), Power BI  
**ML task:** Unsupervised learning / customer clustering

## Important dataset note
The bundled `dataset/Mall_Customers.csv` is a **generated demonstration dataset** with the same five-column schema and 200 rows as the commonly used Mall Customer Segmentation dataset. It is included so the project runs immediately. It is not represented as the original Kaggle records.

For academic submission, you can replace it with the original Kaggle file:
https://www.kaggle.com/datasets/vjchoudhary7/customer-segmentation-tutorial-in-python

Keep the filename `Mall_Customers.csv`. The cleaning script supports both `Gender` and the common alternate header `Genre`.

## 1. Requirements
- Windows 10/11
- Python 3.10 or newer
- VS Code or Jupyter Notebook
- Power BI Desktop (for the dashboard)

## 2. Setup in Windows PowerShell
Open PowerShell inside the `Mall-Customer-Segmentation` folder:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## 3. Run the complete pipeline
```powershell
python src/run_pipeline.py
```

Or run modules one by one:
```powershell
python src/data_cleaning.py
python src/eda.py
python src/kmeans_clustering.py
python src/visualization.py
```

## 4. Outputs
- `dataset/cleaned_customers.csv` – validated and cleaned records
- `outputs/data_quality_report.csv` – cleaning summary
- `outputs/descriptive_statistics.csv` – statistical summary
- `outputs/cluster_evaluation.csv` – inertia and clustering metrics
- `outputs/cluster_profiles.csv` – customer segment profiles
- `outputs/customer_segments.csv` – each customer with cluster assignment
- `models/mall_customer_kmeans.joblib` – saved model and scaler
- `visualizations/*.png` – generated charts

## 5. Methodology
1. Load and validate the raw CSV.
2. Standardize column names and data types.
3. Handle missing numeric values with medians and categorical values with mode.
4. Remove duplicate customer IDs.
5. Validate plausible ranges.
6. Explore demographic and spending patterns.
7. Standardize numeric features using `StandardScaler`.
8. Evaluate k values using inertia, silhouette score, Davies–Bouldin and Calinski–Harabasz scores.
9. Fit a reproducible K-Means baseline with k=5.
10. Profile the resulting clusters in original units.

**Model note:** k=5 is a conventional baseline for this teaching dataset, not a guaranteed optimum. Review the evaluation metrics and cluster interpretability before claiming it is optimal. Cluster numbers are arbitrary labels and can change between runs or datasets.

## 6. SQL
Use `sql/customer_analysis.sql`. Create a SQLite database and import `outputs/customer_segments.csv` after the pipeline completes. Map source headers to SQL-safe names:
- `Annual Income (k$)` → `AnnualIncomeK`
- `Spending Score (1-100)` → `SpendingScore`

## 7. Power BI
Follow `powerbi/POWER_BI_GUIDE.md`. Import the output CSVs, build the suggested report pages and save the resulting file as `powerbi/Customer_Dashboard.pbix`.

A `.pbix` file is not pre-generated because Power BI Desktop owns that binary report format. The project includes the complete dashboard specification and prepared data.

## 8. Notebook
Open `notebooks/Mall_Customer_Analysis.ipynb` in Jupyter and run all cells.

## 9. Academic limitations
The classic mall dataset has only 200 records and does not include transactions, product categories, visit dates, customer lifetime value or actual revenue. Spending Score is a supplied score, not a measured currency amount. Do not claim sales uplift or causal marketing impact from this dataset alone.

## 10. Suggested future enhancements
- Compare K-Means with Agglomerative Clustering and DBSCAN.
- Add PCA for two-dimensional cluster visualization.
- Use bootstrap stability checks.
- Add transaction-level data and RFM analysis.
- Deploy an interactive Streamlit customer-segment explorer.
