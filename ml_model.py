import pandas as pd
import joblib
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sqlalchemy import create_engine

class TransactionConnector:
    def __init__(self, server="localhost", port=3306, database="transaction", username="root", password="@Obama123"):
        self.engine = create_engine(f"mysql+mysqlconnector://{username}:{password}@{server}:{port}/{database}")

    def connect(self):
        return self.engine.connect()

class CustomerCluster:
    def __init__(self, trx: TransactionConnector):
        self.trx = trx
        self.model_path = "data/ml_model.pkl"

    def train(self):
        conn = self.trx.connect()
        query = "SELECT CustomerID, SUM(Quantity*UnitPrice) AS Total FROM transaction GROUP BY CustomerID"
        df = pd.read_sql(query, conn)
        conn.close()
        df = df.dropna()
        X = df[["Total"]].values
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        kmeans = KMeans(n_clusters=3, random_state=42)
        kmeans.fit(X_scaled)
        joblib.dump((kmeans, scaler), self.model_path)
        print("Model trained and saved.")
        return kmeans, scaler

    def predict_new(self, total):
        try:
            model, scaler = joblib.load(self.model_path)
            print("Model loaded.")
        except:
            raise Exception("Model not found. Please train first.")
        X_new = scaler.transform([[total]])
        cluster = model.predict(X_new)[0]
        return cluster

if __name__ == "__main__":
    trx = TransactionConnector()
    model = CustomerCluster(trx)
    model.train()
    print(model.predict_new(200))
