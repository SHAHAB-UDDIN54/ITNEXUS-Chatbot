import os
import sys
import json
import hashlib

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from database.connection import get_db_connection


EMBEDDING_DIMENSION = 1024


def create_content_hash(
    content: str
) -> str:
    """
    Create a SHA256 hash for document content.

    The hash is used to prevent duplicate
    content from being inserted.
    """

    if not content or not content.strip():
        raise ValueError(
            "Content cannot be empty."
        )

    normalized_content = (
        content.strip()
    )

    return hashlib.sha256(
        normalized_content.encode(
            "utf-8"
        )
    ).hexdigest()


def store_embedding(
    content: str,
    embedding: list[float],
    metadata: dict | None = None
) -> int | None:
    """
    Store document content, metadata and embedding
    inside PostgreSQL + pgvector.

    Duplicate content is automatically skipped
    using the SHA256 content hash.

    Returns:
        int: inserted record ID
        None: if content already exists
    """

    if not content or not content.strip():
        raise ValueError(
            "Content cannot be empty."
        )

    if not embedding:
        raise ValueError(
            "Embedding cannot be empty."
        )

    if len(embedding) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Invalid embedding dimension: "
            f"{len(embedding)}. "
            f"Expected {EMBEDDING_DIMENSION}."
        )

    if metadata is None:
        metadata = {}

    content = content.strip()

    content_hash = create_content_hash(
        content
    )

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO document_embeddings
                (
                    content,
                    metadata,
                    embedding,
                    content_hash
                )
            VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s
                )
            ON CONFLICT (content_hash)
            DO NOTHING
            RETURNING id;
        """

        cursor.execute(
            query,
            (
                content,
                json.dumps(metadata),
                embedding,
                content_hash
            )
        )

        result = cursor.fetchone()

        conn.commit()

        if result is None:

            return None

        return result[0]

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
    Return the total number of stored embeddings.
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM document_embeddings;
            """
        )

        count = cursor.fetchone()[0]

        return count

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


def count_unique_content_hashes() -> int:
    """
    Return the number of unique content hashes.
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT COUNT(DISTINCT content_hash)
            FROM document_embeddings
            WHERE content_hash IS NOT NULL;
            """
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

        unique_count = (
            count_unique_content_hashes()
        )

        print(
            "\nDatabase connection: SUCCESS"
        )

        print(
            "Current stored embeddings:",
            count
        )

        print(
            "Unique content hashes:",
            unique_count
        )

        print(
            "\nVector store is ready!"
        )

    except Exception as e:

        print(
            "\nVector store test FAILED!"
        )

        print(
            "Error:",
            e
        )