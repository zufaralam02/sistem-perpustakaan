"""Koneksi PostgreSQL menggunakan Singleton Pattern."""

import os
from pathlib import Path
import psycopg2
from dotenv import load_dotenv


class Database:
    """Singleton pengelola konfigurasi dan koneksi PostgreSQL."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            load_dotenv(Path(__file__).resolve().parent / ".env")
            cls._instance.host = os.getenv("DB_HOST", "localhost")
            cls._instance.port = int(os.getenv("DB_PORT", "5432"))
            cls._instance.dbname = os.getenv("DB_NAME", "perpustakaan_db")
            cls._instance.user = os.getenv("DB_USER", "postgres")
            cls._instance.password = os.getenv("DB_PASSWORD", "postgres")
        return cls._instance

    @classmethod
    def get_instance(cls):
        return cls()

    def connect(self):
        conn = psycopg2.connect(
            host=self.host,
            port=self.port,
            dbname=self.dbname,
            user=self.user,
            password=self.password,
        )
        conn.autocommit = False
        return conn
