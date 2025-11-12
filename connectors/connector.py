import mysql.connector

class Connector:
    def __init__(self, server="localhost", port=3306, database="transaction", username="root", password="@Obama123"):
        self.server = server
        self.port = port
        self.database = database
        self.username = username
        self.password = password
        self.conn = None

    def connect(self):
        self.conn = mysql.connector.connect(
            host=self.server,
            port=self.port,
            database=self.database,
            user=self.username,
            password=self.password
        )
        return self.conn

    def fetchone(self, query, params=None):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchone()

    def fetchall(self, query, params=None):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchall()

    def execute(self, query, params=None):
        cur = self.conn.cursor()
        cur.execute(query, params)
        self.conn.commit()
