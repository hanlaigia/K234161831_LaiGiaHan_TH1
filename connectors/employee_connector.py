import mysql.connector

class EmployeeConnector:
    def __init__(self, server="localhost", port=3306, database="um3la", username="root", password="@Obama123"):
        self.server = server
        self.port = port
        self.database = database
        self.username = username
        self.password = password

    def connect(self):
        return mysql.connector.connect(
            host=self.server,
            port=self.port,
            user=self.username,
            password=self.password,
            database=self.database
        )

    def get_all_employees(self):
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM employee")
        result = cursor.fetchall()
        conn.close()
        return result

    def add_employee(self, name, email, password, role):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO employee (Name, Email, Password, Role) VALUES (%s, %s, %s, %s)",
            (name, email, password, role)
        )
        conn.commit()
        conn.close()

    def update_employee(self, emp_id, name, email, password, role):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE employee SET Name=%s, Email=%s, Password=%s, Role=%s WHERE EmployeeID=%s",
            (name, email, password, role, emp_id)
        )
        conn.commit()
        conn.close()

    def delete_employee(self, emp_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM employee WHERE EmployeeID=%s", (emp_id,))
        conn.commit()
        conn.close()
