from PyQt6 import QtWidgets, uic
import sys
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from sqlalchemy import create_engine
from urllib.parse import quote_plus

class MainReporter(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("MainReporter.ui", self)
        self.password = quote_plus("@Obama123")
        self.engine = create_engine(f"mysql+mysqlconnector://root:{self.password}@localhost:3306/um3la")

        # Kết nối các button
        self.pushButtonTopTransaction.clicked.connect(self.show_top_transaction)
        self.pushButtonTopCustomers.clicked.connect(self.show_top_customers)
        self.pushButtonPlot.clicked.connect(self.show_distribution)
        self.pushButtonLogout.clicked.connect(self.close)

        # Khởi tạo vùng biểu đồ
        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)
        self.layoutChart.addWidget(self.canvas)

    # ----------------------------------------------------
    # Top giao dịch lớn nhất
    # ----------------------------------------------------
    def show_top_transaction(self):
        try:
            conn = self.engine.connect()
            query = """
                SELECT InvoiceNo, (Quantity * UnitPrice) AS Value
                FROM transaction
                ORDER BY Value DESC
                LIMIT 1
            """
            df = pd.read_sql(query, conn)
            conn.close()

            if not df.empty:
                inv = df['InvoiceNo'][0]
                val = df['Value'][0]
                self.labelResult.setText(f"<b>Giao dịch lớn nhất:</b> InvoiceNo: {inv}, Giá trị: {val:,.2f}")
            else:
                self.labelResult.setText("Không có dữ liệu giao dịch.")
        except Exception as e:
            self.labelResult.setText(f"Lỗi: {str(e)}")

    # ----------------------------------------------------
    # Top N khách hàng theo khoảng thời gian
    # ----------------------------------------------------
    def show_top_customers(self):
        try:
            n = int(self.lineEditN.text().strip())
            t1 = self.lineEditT1.text().strip()
            t2 = self.lineEditT2.text().strip()

            if not (t1 and t2):
                self.labelResult.setText("⚠️ Vui lòng nhập khoảng thời gian (T1, T2).")
                return

            conn = self.engine.connect()
            query = f"""
                SELECT CustomerID, SUM(Quantity * UnitPrice) AS Total
                FROM transaction
                WHERE STR_TO_DATE(InvoiceDate, '%d/%m/%Y %H:%i')
                      BETWEEN STR_TO_DATE('{t1}', '%Y-%m-%d')
                      AND STR_TO_DATE('{t2}', '%Y-%m-%d')
                GROUP BY CustomerID
                ORDER BY Total DESC
                LIMIT {n}
            """
            df = pd.read_sql(query, conn)
            conn.close()

            if df.empty:
                self.labelResult.setText("Không có dữ liệu trong khoảng thời gian đã chọn.")
                self.tableWidget.clear()
                return

            self.tableWidget.setRowCount(len(df))
            self.tableWidget.setColumnCount(2)
            self.tableWidget.setHorizontalHeaderLabels(["CustomerID", "Tổng giá trị"])

            for i, row in df.iterrows():
                self.tableWidget.setItem(i, 0, QtWidgets.QTableWidgetItem(str(row["CustomerID"])))
                self.tableWidget.setItem(i, 1, QtWidgets.QTableWidgetItem(f"{row['Total']:,.2f}"))

            self.tableWidget.resizeColumnsToContents()
            self.labelResult.setText(f"<b>Top {n} khách hàng</b> từ {t1} đến {t2}")
        except Exception as e:
            self.labelResult.setText(f"Lỗi: {str(e)}")

    # ----------------------------------------------------
    # Biểu đồ phân bố đơn hàng theo năm & quốc gia
    # ----------------------------------------------------
    def show_distribution(self):
        try:
            conn = self.engine.connect()
            query = """
                SELECT 
                    SUBSTRING(InvoiceDate, 7, 4) AS Year,
                    Country,
                    COUNT(*) AS Orders
                FROM transaction
                WHERE Country IS NOT NULL
                GROUP BY Year, Country
                ORDER BY Year
            """
            df = pd.read_sql(query, conn)
            conn.close()

            if df.empty:
                self.labelResult.setText("Không có dữ liệu để vẽ biểu đồ.")
                return

            df = df.pivot_table(values="Orders", index="Year", columns="Country", fill_value=0)

            self.figure.clear()
            ax = self.figure.add_subplot(111)
            df.plot(kind="bar", ax=ax)
            ax.set_title("Phân bố đơn hàng theo năm và quốc gia")
            ax.set_xlabel("Năm")
            ax.set_ylabel("Số đơn hàng")
            self.canvas.draw()

            self.labelResult.setText("<b>Biểu đồ phân bố đơn hàng</b>")
        except Exception as e:
            self.labelResult.setText(f"Lỗi: {str(e)}")

# ----------------------------------------------------
# Chạy chương trình
# ----------------------------------------------------
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainReporter()
    window.show()
    app.exec()
