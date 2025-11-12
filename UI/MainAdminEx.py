from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QTableWidgetItem, QMessageBox
import sys
from connectors.employee_connector import EmployeeConnector
from connectors.transaction_connector import TransactionConnector
import pandas as pd


class MainAdmin(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("MainAdmin.ui", self)

        # Khởi tạo connector
        self.emp_db = EmployeeConnector()
        self.trans_db = TransactionConnector()

        # Liên kết nút CRUD
        self.btnLoadEmp.clicked.connect(self.load_employees)
        self.btnAddEmp.clicked.connect(self.add_employee)
        self.btnEditEmp.clicked.connect(self.edit_employee)
        self.btnDelEmp.clicked.connect(self.delete_employee)

        # Liên kết nút thống kê
        self.btnInvoiceMax.clicked.connect(self.show_invoice_max)
        self.btnTopCustomer.clicked.connect(self.show_top_customer)
        self.btnDistribution.clicked.connect(self.show_distribution)

        # Nút Logout
        self.btnLogout.clicked.connect(self.close)

        # Load danh sách nhân viên khi mở
        self.load_employees()

    # ======= CRUD EMPLOYEE =======

    def load_employees(self):
        data = self.emp_db.get_all_employees()
        self.tableEmployee.setRowCount(len(data))
        self.tableEmployee.setColumnCount(5)
        self.tableEmployee.setHorizontalHeaderLabels(["ID", "Name", "Email", "Password", "Role"])

        for row_idx, emp in enumerate(data):
            self.tableEmployee.setItem(row_idx, 0, QTableWidgetItem(str(emp["EmployeeID"])))
            self.tableEmployee.setItem(row_idx, 1, QTableWidgetItem(emp["Name"]))
            self.tableEmployee.setItem(row_idx, 2, QTableWidgetItem(emp["Email"]))
            self.tableEmployee.setItem(row_idx, 3, QTableWidgetItem(emp["Password"]))
            self.tableEmployee.setItem(row_idx, 4, QTableWidgetItem(emp["Role"]))

    def add_employee(self):
        name = self.txtName.text()
        email = self.txtEmail.text()
        password = self.txtPassword.text()
        role = self.txtRole.text()
        if not all([name, email, password, role]):
            QMessageBox.warning(self, "Warning", "Vui lòng nhập đủ thông tin.")
            return
        self.emp_db.add_employee(name, email, password, role)
        QMessageBox.information(self, "Success", "Thêm nhân viên thành công.")
        self.load_employees()

    def edit_employee(self):
        selected = self.tableEmployee.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Warning", "Chọn nhân viên cần sửa.")
            return
        emp_id = self.tableEmployee.item(selected, 0).text()
        name = self.txtName.text()
        email = self.txtEmail.text()
        password = self.txtPassword.text()
        role = self.txtRole.text()
        self.emp_db.update_employee(emp_id, name, email, password, role)
        QMessageBox.information(self, "Success", "Cập nhật nhân viên thành công.")
        self.load_employees()

    def delete_employee(self):
        selected = self.tableEmployee.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Warning", "Chọn nhân viên cần xóa.")
            return
        emp_id = self.tableEmployee.item(selected, 0).text()
        self.emp_db.delete_employee(emp_id)
        QMessageBox.information(self, "Success", "Đã xóa nhân viên.")
        self.load_employees()

    # ======= STATISTICS =======

    def show_invoice_max(self):
        df = self.trans_db.get_invoice_max_value()
        if df.empty:
            self.txtStats.setText("Không có dữ liệu hợp lệ.")
        else:
            self.txtStats.setText(f"Hóa đơn có giá trị lớn nhất:\n\n{df.to_string(index=False)}")

    def show_top_customer(self):
        n = 5
        t1 = "2010-12-01"
        t2 = "2011-12-31"
        df = self.trans_db.get_top_customers(n, t1, t2)
        if df.empty:
            self.txtStats.setText("Không có dữ liệu phù hợp.")
        else:
            self.txtStats.setText(f"TOP {n} khách hàng giao dịch lớn nhất:\n\n{df.to_string(index=False)}")

    def show_distribution(self):
        df = self.trans_db.get_distribution_by_year_country()
        if df.empty:
            self.txtStats.setText("Không có dữ liệu phân bố.")
        else:
            self.txtStats.setText(f"Phân bố đơn hàng theo năm và quốc gia:\n\n{df.to_string(index=False)}")


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainAdmin()
    window.show()
    sys.exit(app.exec())
