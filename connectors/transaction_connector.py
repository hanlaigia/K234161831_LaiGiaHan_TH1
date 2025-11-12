import mysql.connector
import pandas as pd

class TransactionConnector:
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

    def get_invoice_max_value(self):
        conn = self.connect()
        query = """
            SELECT InvoiceNo, SUM(Quantity * UnitPrice) AS TotalValue
            FROM transaction
            WHERE Quantity > 0 AND UnitPrice > 0
            GROUP BY InvoiceNo
            ORDER BY TotalValue DESC
            LIMIT 1
        """
        df = pd.read_sql(query, conn)
        conn.close()
        return df

    def get_top_customers(self, n, t1, t2):
        conn = self.connect()
        query = f"""
            SELECT CustomerID, SUM(Quantity * UnitPrice) AS TotalValue
            FROM transaction
            WHERE InvoiceDate BETWEEN '{t1}' AND '{t2}'
            AND Quantity > 0 AND UnitPrice > 0
            GROUP BY CustomerID
            ORDER BY TotalValue DESC
            LIMIT {n}
        """
        df = pd.read_sql(query, conn)
        conn.close()
        return df

    def get_distribution_by_year_country(self):
        conn = self.connect()
        query = """
            SELECT YEAR(STR_TO_DATE(InvoiceDate, '%d/%m/%Y %H:%i')) AS Year,
                   Country,
                   SUM(Quantity * UnitPrice) AS TotalValue
            FROM transaction
            WHERE Quantity > 0 AND UnitPrice > 0 AND InvoiceDate IS NOT NULL
            GROUP BY Year, Country
            ORDER BY Year
        """
        df = pd.read_sql(query, conn)
        conn.close()
        return df
