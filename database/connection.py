import os
from pathlib import Path

from dotenv import load_dotenv
import psycopg2
from pgvector.psycopg2 import register_vector


# ============================================================
# Load .env
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)


# ============================================================
# Database configuration
# ============================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:admin123@localhost:5432/INTEXUS"
)


# ============================================================
# Database connection
# ============================================================

def get_db_connection():
    try:
        conn = psycopg2.connect(DATABASE_URL)

        # Register pgvector with psycopg2
        register_vector(conn)

        return conn

    except Exception as e:
        raise Exception(
            f"Failed to connect to PostgreSQL. "
            f"Error: {e}"
        )


# ============================================================
# Connection test
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("       INTEXUS DATABASE CONNECTION TEST")
    print("=" * 60)

    try:

        conn = get_db_connection()

        cursor = conn.cursor()

        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]

        print("\nDatabase connection: SUCCESS")
        print("PostgreSQL:")
        print(version)

        cursor.close()
        conn.close()

        print("\nConnection closed successfully.")

    except Exception as e:

        print("\nDatabase connection: FAILED")
        print("Error:", e)