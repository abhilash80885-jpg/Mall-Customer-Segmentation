from data_cleaning import clean_data
from eda import run_eda
from kmeans_clustering import train_clustering
from visualization import make_visualizations

if __name__ == "__main__":
    clean_data()
    run_eda()
    train_clustering()
    make_visualizations()
    print("\nPIPELINE COMPLETED SUCCESSFULLY.")
