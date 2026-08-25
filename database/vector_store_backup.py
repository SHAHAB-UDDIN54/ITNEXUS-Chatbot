import os
import sys
import json

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from database.connection import get_db_connection


def store_embedding(
    content: str,
    embedding: list[float],
    metadata: dict | None = None
) -> int:
    """
    Store document content, metadata and its embedding
    inside PostgreSQL + pgvector.

    Returns:
        int: ID of the inserted record.
    """

    if not content or not content.strip():
        raise ValueError("Content cannot be empty.")

    if not embedding:
        raise ValueError("Embedding cannot be empty.")

    # BGE-M3 must produce 1024-dimensional vectors
    if len(embedding) != 1024:
        raise ValueError(
            f"Invalid embedding dimension: {len(embedding)}. "
            "Expected 1024."
        )

    if metadata is None:
        metadata = {}

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO document_embeddings
                (content, metadata, embedding)
            VALUES
                (%s, %s, %s)
            RETURNING id;
        """

        cursor.execute(
            query,
            (
                content.strip(),
                json.dumps(metadata),
                embedding
            )
        )

        record_id = cursor.fetchone()[0]

        conn.commit()

        return record_id

    except Exception as e:

        if conn:
            conn.rollback()

        raise Exception(
            f"Failed to store embedding: {e}"
        )

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


def count_embeddings() -> int:
    """
    Return the number of stored embeddings.
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM document_embeddings;"
        )

        count = cursor.fetchone()[0]

        return count

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


if __name__ == "__main__":

    print("=" * 60)
    print("       INTEXUS VECTOR STORE TEST")
    print("=" * 60)

    try:

        count = count_embeddings()

        print("\nDatabase connection: SUCCESS")
        print("Current stored embeddings:", count)

        print("\nVector store is ready!")

    except Exception as e:

        print("\nVector store test FAILED!")
        print("Error:", e)