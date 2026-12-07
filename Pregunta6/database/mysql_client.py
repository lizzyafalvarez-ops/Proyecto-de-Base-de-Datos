import os

import mysql.connector
import pandas as pd


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        database=os.getenv("MYSQL_DATABASE", "AquaLife"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "root"),
    )


def fetch(sql: str, params=None) -> pd.DataFrame:
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        cursor.close()
        return pd.DataFrame(rows)
    finally:
        conn.close()


def execute(sql: str, params=None) -> int:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        return cursor.rowcount
    finally:
        conn.close()


def call_procedure(params=None):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_analisis_usuario", params)
        for result in cursor.stored_results():
            rows = result.fetchall()
            return pd.DataFrame(rows)
        return pd.DataFrame()
    finally:
        conn.close()
