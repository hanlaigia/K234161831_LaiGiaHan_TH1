from PyQt6 import QtWidgets, uic
import sys
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

class CustomerClusterApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("CustomerCluster.ui", self)
        self.password = quote_plus("@Obama123")
        self.engine = create_engine(f"mysql+mysqlconnector://root:{self.password}@localhost:3306/um3la")

        # setup chart region
        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)
        self.layoutChart.addWidget(self.canvas)

        # setup buttons
        self.pushButtonTrain.clicked.connect(self.train_model)
        self.pushButtonShowClusters.clicked.connect(self.show_clusters)
        self.pushButtonClose.clicked.connect(self.close)

        self.df_clusters = None

    # --------------------------------------------------------
    # Train K-Means model & show Elbow curve
    # --------------------------------------------------------
    def train_model(self):
        try:
            conn = self.engine.connect()
            query = """
                SELECT CustomerID, SUM(Quantity * UnitPrice) AS Total
                FROM transaction
                WHERE CustomerID IS NOT NULL
                GROUP BY CustomerID
            """
            df = pd.read_sql(query, conn)
            conn.close()

            if df.empty:
                self.labelResult.setText("⚠️ Không có dữ liệu để huấn luyện.")
                return

            X = df[['Total']].values

            wcss = []
            for k in range(1, 10):
                kmeans = KMeans(n_clusters=k, random_state=42)
                kmeans.fit(X)
                wcss.append(kmeans.inertia_)

            self.figure.clear()
            ax = self.figure.add_subplot(111)
            ax.plot(range(1, 10), wcss, marker='o', linestyle='--', color='b')
            ax.set_title("Elbow Method – Chọn số cụm tối ưu (k)")
            ax.set_xlabel("Số cụm (k)")
            ax.set_ylabel("WCSS")
            self.canvas.draw()

            self.labelResult.setText("✅ Đã vẽ biểu đồ Elbow. Quan sát điểm gãy để chọn số cụm phù hợp.")
        except Exception as e:
            self.labelResult.setText(f"Lỗi: {str(e)}")

    # --------------------------------------------------------
    # Gom cụm & hiển thị danh sách khách hàng theo cụm
    # --------------------------------------------------------
    def show_clusters(self):
        try:
            n_clusters = int(self.lineEditClusters.text().strip())

            conn = self.engine.connect()
            query = """
                SELECT CustomerID, SUM(Quantity * UnitPrice) AS Total
                FROM transaction
                WHERE CustomerID IS NOT NULL
                GROUP BY CustomerID
            """
            df = pd.read_sql(query, conn)
            conn.close()

            if df.empty:
                self.labelResult.setText("Không có dữ liệu khách hàng.")
                return

            X = df[['Total']].values
            model = KMeans(n_clusters=n_clusters, random_state=42)
            df['Cluster'] = model.fit_predict(X)

            self.df_clusters = df

            # Hiển thị lên bảng
            self.tableWidget.setRowCount(len(df))
            self.tableWidget.setColumnCount(3)
            self.tableWidget.setHorizontalHeaderLabels(["CustomerID", "Total", "Cụm"])
            for i, row in df.iterrows():
                self.tableWidget.setItem(i, 0, QtWidgets.QTableWidgetItem(str(row['CustomerID'])))
                self.tableWidget.setItem(i, 1, QtWidgets.QTableWidgetItem(f"{row['Total']:.2f}"))
                self.tableWidget.setItem(i, 2, QtWidgets.QTableWidgetItem(str(row['Cluster'])))
            self.tableWidget.resizeColumnsToContents()

            # Biểu đồ scatter
            self.figure.clear()
            ax = self.figure.add_subplot(111)
            scatter = ax.scatter(df['CustomerID'], df['Total'], c=df['Cluster'], cmap='rainbow')
            ax.set_title(f"Gom cụm khách hàng (K={n_clusters})")
            ax.set_xlabel("CustomerID")
            ax.set_ylabel("Tổng giá trị mua hàng")
            self.canvas.draw()

            self.labelResult.setText(f"✅ Đã gom cụm {n_clusters} nhóm khách hàng.")
        except Exception as e:
            self.labelResult.setText(f"Lỗi: {str(e)}")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = CustomerClusterApp()
    window.show()
    app.exec()
