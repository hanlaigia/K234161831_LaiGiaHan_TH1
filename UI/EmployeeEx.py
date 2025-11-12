import sys
from PyQt6 import QtWidgets, uic
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
import pandas as pd

class EmployeeApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("Employee.ui", self)
        self.password = quote_plus("@Obama123")
        self.engine = create_engine(f"mysql+mysqlconnector://root:{self.password}@localhost:3306/um3la")
        self.pushButtonNew.clicked.connect(self.clear_form)
        self.pushButtonSave.clicked.connect(self.save_employee)
        self.pushButtonUpdate.clicked.connect(self.update_employee)
        self.pushButtonDelete.clicked.connect(self.delete_employee)
        self.tableWidgetEmployeeList.cellClicked.connect(self.load_to_form)
        self.load_data()

    def load_data(self):
        conn = self.engine.connect()
        df = pd.read_sql("SELECT EmployeeID, Name, Email, Role FROM employee", conn)
        conn.close()
        self.tableWidgetEmployeeList.setRowCount(len(df))
        self.tableWidgetEmployeeList.setColumnCount(4)
        self.tableWidgetEmployeeList.setHorizontalHeaderLabels(["EmployeeID", "Name", "Email", "Role"])
        for i, row in df.iterrows():
            self.tableWidgetEmployeeList.setItem(i, 0, QtWidgets.QTableWidgetItem(str(row["EmployeeID"])))
            self.tableWidgetEmployeeList.setItem(i, 1, QtWidgets.QTableWidgetItem(row["Name"]))
            self.tableWidgetEmployeeList.setItem(i, 2, QtWidgets.QTableWidgetItem(row["Email"]))
            self.tableWidgetEmployeeList.setItem(i, 3, QtWidgets.QTableWidgetItem(row["Role"]))
        self.tableWidgetEmployeeList.resizeColumnsToContents()

    def clear_form(self):
        self.lineEditEmployeeID.clear()
        self.lineEditName.clear()
        self.lineEditEmail.clear()
        self.lineEditRole.clear()
        self.lineEditPassword.clear()

    def save_employee(self):
        try:
            name = self.lineEditName.text()
            email = self.lineEditEmail.text()
            role = self.lineEditRole.text()
            password = self.lineEditPassword.text()
            if not all([name, email, role, password]):
                QtWidgets.QMessageBox.warning(self, "Warning", "Please fill all fields.")
                return
            conn = self.engine.connect()
            query = text("INSERT INTO employee (Name, Email, Password, Role) VALUES (:name, :email, :password, :role)")
            conn.execute(query, {"name": name, "email": email, "password": password, "role": role})
            conn.commit()
            conn.close()
            self.load_data()
            QtWidgets.QMessageBox.information(self, "Success", "Employee added successfully.")
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Error", str(e))

    def update_employee(self):
        try:
            emp_id = self.lineEditEmployeeID.text()
            name = self.lineEditName.text()
            email = self.lineEditEmail.text()
            role = self.lineEditRole.text()
            password = self.lineEditPassword.text()
            if not emp_id:
                QtWidgets.QMessageBox.warning(self, "Warning", "Select an employee to update.")
                return
            conn = self.engine.connect()
            query = text("UPDATE employee SET Name=:name, Email=:email, Role=:role, Password=:password WHERE EmployeeID=:id")
            conn.execute(query, {"id": emp_id, "name": name, "email": email, "role": role, "password": password})
            conn.commit()
            conn.close()
            self.load_data()
            QtWidgets.QMessageBox.information(self, "Success", "Employee updated successfully.")
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Error", str(e))

    def delete_employee(self):
        try:
            emp_id = self.lineEditEmployeeID.text()
            if not emp_id:
                QtWidgets.QMessageBox.warning(self, "Warning", "Select an employee to delete.")
                return
            conn = self.engine.connect()
            query = text("DELETE FROM employee WHERE EmployeeID=:id")
            conn.execute(query, {"id": emp_id})
            conn.commit()
            conn.close()
            self.load_data()
            QtWidgets.QMessageBox.information(self, "Success", "Employee deleted successfully.")
            self.clear_form()
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Error", str(e))

    def load_to_form(self, row, column):
        self.lineEditEmployeeID.setText(self.tableWidgetEmployeeList.item(row, 0).text())
        self.lineEditName.setText(self.tableWidgetEmployeeList.item(row, 1).text())
        self.lineEditEmail.setText(self.tableWidgetEmployeeList.item(row, 2).text())
        self.lineEditRole.setText(self.tableWidgetEmployeeList.item(row, 3).text())

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = EmployeeApp()
    window.show()
    app.exec()
