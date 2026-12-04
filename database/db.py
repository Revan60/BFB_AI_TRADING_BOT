import sqlite3
from config import DATABASE_NAME


def get_connection():
    conn = sqlite3.connect(
        DATABASE_NAME,
        timeout=30
    )
    return conn