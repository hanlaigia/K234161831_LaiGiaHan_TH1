from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox
import sys
import mysql.connector

class Login(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("Login.ui", self)
        self.pushButtonLogin.clicked.connect(self.handle_login)
        self.pushButtonClose.clicked.connect(self.close)
        self.failed_attempts = 0
        self.max_attempts = 3

    def handle_login(self):
        username = self.lineEditUsername.text().strip()
        password = self.lineEditPassword.text().strip()

        if self.failed_attempts >= self.max_attempts:
            QMessageBox.warning(self, "Locked", "Login has been locked after 3 failed attempts.")
            self.pushButtonLogin.setEnabled(False)
            return

        try:
            conn = mysql.connector.connect(
                host="localhost",
                port=3306,
                user="root",
                password="@Obama123",
                database="um3la"
            )
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM employee WHERE Name=%s AND Password=%s", (username, password))
            result = cursor.fetchone()

            if result:
                role = result["Role"]
                QMessageBox.information(self, "Login Success", f"Welcome {username}! Role: {role}")
                # Tùy theo Role, mở giao diện khác ở đây
                # if role == "admin": open_admin_window()
                # elif role == "technical": open_tech_window()
                # else: open_reporter_window()
            else:
                self.failed_attempts += 1
                QMessageBox.warning(self, "Error", f"Invalid credentials. Attempt {self.failed_attempts}/3.")

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", f"Cannot connect to MySQL: {err}")

        finally:
            try:
                cursor.close()
                conn.close()
            except:
                pass


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = Login()
    window.show()
    sys.exit(app.exec())
