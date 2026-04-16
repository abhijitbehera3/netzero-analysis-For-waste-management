import mysql.connector
from mysql.connector import Error
import hashlib
import csv
from pathlib import Path

# -------------------------------------------------
# MySQL Configuration (XAMPP – Windows)
# -------------------------------------------------
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",        # keep empty for XAMPP default
    "database": "net_zero",
    "port": 3307,
    "auth_plugin": "mysql_native_password"
}

SCHEMA = Path(__file__).parent / "models.sql"

# -------------------------------------------------
# DATABASE CONNECTION
# -------------------------------------------------
def get_conn():
    try:
        return mysql.connector.connect(**MYSQL_CONFIG)
    except Error as e:
        print("❌ MySQL Connection Error:", e)
        raise


def init_db():
    """Create tables using models.sql"""
    with open(SCHEMA, "r", encoding="utf-8") as f:
        sql_script = f.read()

    conn = get_conn()
    cur = conn.cursor()

    for stmt in sql_script.split(";"):
        if stmt.strip():
            cur.execute(stmt)

    conn.commit()
    cur.close()
    conn.close()


# -------------------------------------------------
# USER AUTHENTICATION
# -------------------------------------------------
def create_user(username, password, fullname=None):
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO users (username, password_hash, fullname)
            VALUES (%s, %s, %s)
            """,
            (username, password_hash, fullname),
        )
        conn.commit()
        return True
    except mysql.connector.IntegrityError:
        return False
    finally:
        cur.close()
        conn.close()


def verify_user(username, password):
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    conn = get_conn()
    cur = conn.cursor(dictionary=True)

    cur.execute(
        "SELECT password_hash FROM users WHERE username=%s",
        (username,)
    )
    row = cur.fetchone()

    cur.close()
    conn.close()

    return row is not None and row["password_hash"] == password_hash


# -------------------------------------------------
# WASTE & CARBON EMISSIONS DATA
# -------------------------------------------------
def insert_record(data: dict):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO waste_emissions
        (record_date, city, waste_tons, energy_mwh, transport_km, co2_emission)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            data["record_date"],
            data["city"],
            data["waste_tons"],
            data["energy_mwh"],
            data["transport_km"],
            data["co2_emission"],
        ),
    )

    conn.commit()
    cur.close()
    conn.close()


def load_sample(csv_path):
    """Load CSV sample data"""
    conn = get_conn()
    cur = conn.cursor()

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [
            (
                r["record_date"],
                r["city"],
                float(r["waste_tons"]),
                float(r["energy_mwh"]),
                float(r["transport_km"]),
                float(r["co2_emission"]),
            )
            for r in reader
        ]

    cur.executemany(
        """
        INSERT INTO waste_emissions
        (record_date, city, waste_tons, energy_mwh, transport_km, co2_emission)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        rows
    )

    conn.commit()
    cur.close()
    conn.close()


def query_data(query="SELECT * FROM waste_emissions", params=()):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)

    cur.execute(query, params)
    results = cur.fetchall()

    cur.close()
    conn.close()
    return results
