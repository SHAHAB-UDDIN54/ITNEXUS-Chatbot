import os
import sys

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from database.connection import (
    get_db_connection
)


def init_db():

    conn = None
    cursor = None

    try:

        conn = get_db_connection()

        cursor = conn.cursor()

        # ==========================================
        # PGVECTOR
        # ==========================================

        cursor.execute(
            """
            CREATE EXTENSION IF NOT EXISTS vector;
            """
        )

        # ==========================================
        # KNOWLEDGE BASE
        # ==========================================

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS
            document_embeddings (

                id SERIAL PRIMARY KEY,

                content TEXT NOT NULL,

                metadata JSONB NOT NULL,

                embedding VECTOR(1024) NOT NULL,

                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # ==========================================
        # FEEDBACK
        # ==========================================

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (

                id SERIAL PRIMARY KEY,

                question TEXT NOT NULL,

                answer TEXT,

                feedback VARCHAR(10) NOT NULL
                    CHECK (
                        feedback IN ('yes', 'no')
                    ),

                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # ==========================================
        # REVIEW QUESTIONS
        # ==========================================

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS review_questions (

                id SERIAL PRIMARY KEY,

                question TEXT NOT NULL,

                answer TEXT,

                status VARCHAR(20)
                    NOT NULL
                    DEFAULT 'pending'
                    CHECK (
                        status IN (
                            'pending',
                            'reviewed'
                        )
                    ),

                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP,

                reviewed_at TIMESTAMP NULL
            );
            """
        )

        conn.commit()

        print(
            "Database initialized successfully."
        )

    except Exception as e:

        if conn:
            conn.rollback()

        print(
            "Database initialization failed:"
        )

        print(e)

        raise

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


if __name__ == "__main__":

    init_db()