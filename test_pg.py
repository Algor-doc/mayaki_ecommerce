# test_pg.py
from pathlib import Path
from dotenv import load_dotenv
import os
import psycopg2

# 1) charger .env à partir de la racine du projet
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")  # ou load_dotenv() si .env est dans CWD

# 2) afficher la variable (debug — retire ensuite pour sécurité)
print("DBG DB_NAME:", os.getenv("DB_NAME"))
print("DBG DB_USER:", os.getenv("DB_USER"))
print("DBG DB_PASS set?:", bool(os.getenv("DB_PASS")))

# 3) tenter la connexion
try:
    conn = psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS"),  # récupère DB_PASS depuis .env
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=os.getenv("DB_PORT", "5432"),
    )
    print("Connexion psycopg2 OK ✅")
    conn.close()
except Exception as e:
    print("Erreur psycopg2:", e)
