from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import pandas as pd
import joblib
import matplotlib.pyplot as plt

class CustomerCluster:
    def __init__(self, conn):
        self.conn = conn

    def load_data(self):
        df = pd.read_sql("SELECT CustomerID, SUM(Quantity*UnitPrice) AS TotalSpend FROM transaction GROUP BY CustomerID", self.conn)
        return df.dropna()

    def train_kmeans(self, k=4):
        df = self.load_data()
        X = StandardScaler().fit_transform(df[['TotalSpend']])
        model = KMeans(n_clusters=k, random_state=42)
        model.fit(X)
        df['Cluster'] = model.labels_
        joblib.dump(model, 'data/ml_model.pkl')
        return df

    def predict_new(self, total_spend):
        model = joblib.load('data/ml_model.pkl')
        X_new = [[total_spend]]
        return model.predict(X_new)[0]
