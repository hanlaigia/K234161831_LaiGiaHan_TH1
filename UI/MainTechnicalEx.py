from PyQt6 import QtWidgets, uic
import sys
from connectors.employee_connector import EmployeeConnector
from connectors.transaction_connector import TransactionConnector
from ml_model import CustomerCluster
import matplotlib.pyplot as plt

class MainTechnical(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("UI/MainTechnical.ui", self)
        self.emp = EmployeeConnector()
        self.trx = TransactionConnector()
        self.btnLogout.clicked.connect(self.close)
        self.btnRefresh.clicked.connect(self.load_data)
        self.btnTrain.clicked.connect(self.train_model)
        self.btnPredict.clicked.connect(self.predict_model)
        self.btnChart.clicked.connect(self.show_chart)
        self.load_data()

    def load_data(self):
        data = self.emp.get_all()
        self.tableEmployee.setRowCount(len(data))
        self.tableEmployee.setColumnCount(5)
        self.tableEmployee.setHorizontalHeaderLabels(["ID", "Name", "Email", "Password", "Role"])
        for r, row in enumerate(data):
            self.tableEmployee.setItem(r, 0, QtWidgets.QTableWidgetItem(str(row["EmployeeID"])))
            self.tableEmployee.setItem(r, 1, QtWidgets.QTableWidgetItem(row["Name"]))
            self.tableEmployee.setItem(r, 2, QtWidgets.QTableWidgetItem(row["Email"]))
            self.tableEmployee.setItem(r, 3, QtWidgets.QTableWidgetItem(row["Password"]))
            self.tableEmployee.setItem(r, 4, QtWidgets.QTableWidgetItem(row["Role"]))

    def train_model(self):
        model = CustomerCluster(self.trx.conn)
        df = model.train_kmeans()
        self.textOutput.setText(df.head().to_string())

    def predict_model(self):
        total, ok = QtWidgets.QInputDialog.getDouble(self, "Predict", "Enter total spend:")
        if ok:
            model = CustomerCluster(self.trx.conn)
            cluster = model.predict_new(total)
            self.textOutput.setText(f"Predicted Cluster: {cluster}")

    def show_chart(self):
        df = self.trx.order_distribution()
        df.plot(kind="bar", x="Country", y="OrderCount", figsize=(10,5))
        plt.show()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainTechnical()
    window.show()
    app.exec()
