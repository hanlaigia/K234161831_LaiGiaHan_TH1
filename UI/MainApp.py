from PyQt6 import QtWidgets, uic
import sys

class MainApp(QtWidgets.QMainWindow):
    def __init__(self, role):
        super().__init__()
        if role == "admin":
            uic.loadUi("UI/MainAdmin.ui", self)
        elif role == "technical":
            uic.loadUi("UI/MainTechnical.ui", self)
        else:
            uic.loadUi("UI/MainReporter.ui", self)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainApp("admin")
    window.show()
    app.exec()
