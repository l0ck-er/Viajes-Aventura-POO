import os
import pymysql
from dotenv import load_dotenv

load_dotenv()


class DatabaseConnection:
    def __init__(self):
        self._host = os.getenv("DB_HOST", "localhost")
        self._port = int(os.getenv("DB_PORT", 3306))
        self._user = os.getenv("DB_USER", "root")
        self._password = os.getenv("DB_PASSWORD", "")
        self._database = os.getenv("DB_NAME", "viajes_aventura_db")

    def get_connection(self):
        try:
            return pymysql.connect(
                host=self._host,
                port=self._port,
                user=self._user,
                password=self._password,
                database=self._database,
                charset="utf8mb4",
                autocommit=False,
            )
        except pymysql.MySQLError as e:
            print(f"[ERROR CONEXIÓN BD] No se pudo conectar a MySQL: {e}")
            return None
