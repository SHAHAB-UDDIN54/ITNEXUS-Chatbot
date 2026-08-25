import os
import sys
import hashlib
import json


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)


# ============================================================
# PROJECT IMPORTS
# ============================================================

from scraper.crawler import crawl_website

from ingestion.chunker import chunk_text

from ingestion.embedding import create_embeddings

from database.connection import get_db_connection


# ============================================================
# CONFIGURATION
# ============================================================

WEBSITE_URL = "https://itnexus.org/"

MAX_PAGES = 1000

CHUNK_SIZE = 800

CHUNK_OVERLAP = 120

EMBEDDING_DIMENSION = 1024


# ============================================================
# CONTENT HASH
# ============================================================

def create_content_hash(text: str) -> str:
    """
    Create SHA256 hash for normalized content.

    This hash is used to prevent duplicate
    chunks from being inserted into PostgreSQL.
    """

    if not text or not text.strip():
        raise ValueError(
            "Content cannot be empty."
        )

    normalized_text = text.strip()

    return hashlib.sha256(
        normalized_text.encode("utf-8")
    ).hexdigest()


# ============================================================
# INSERT DOCUMENTS
# ============================================================

def insert_documents(documents: list[dict]) -> None:
    """
    Chunk website documents, create embeddings,
    and store them inside PostgreSQL + pgvector.

    Duplicate content is automatically skipped
    using content_hash.
    """

    if not documents:
        print(
            "No documents to insert."
        )
        return

    conn = None
    cursor = None

    total_chunks = 0
    inserted_chunks = 0
    skipped_chunks = 0

    try:

        # ----------------------------------------------------
        # Database connection
        # ----------------------------------------------------

        conn = get_db_connection()

        cursor = conn.cursor()

        # ----------------------------------------------------
        # Process every crawled page
        # ----------------------------------------------------

        for page_number, document in enumerate(
            documents,
            start=1
        ):

            url = document.get(
                "url",
                ""
            )

            title = document.get(
                "title",
                ""
            )

            text = document.get(
                "text",
                ""
            )

            if not text or not text.strip():

                print(
                    f"\nSkipping empty page: {url}"
                )

                continue

            print(
                "\n" + "-" * 60
            )

            print(
                f"Processing page "
                f"{page_number}/{len(documents)}"
            )

            print(
                "URL:",
                url
            )

            # ------------------------------------------------
            # Chunk text
            # ------------------------------------------------

            chunks = chunk_text(
                text,
                chunk_size=CHUNK_SIZE,
                overlap=CHUNK_OVERLAP
            )

            print(
                "Chunks:",
                len(chunks)
            )

            if not chunks:
                continue

            # ------------------------------------------------
            # Create embeddings in batch
            # ------------------------------------------------

            print(
                f"Creating embeddings for "
                f"{len(chunks)} chunks..."
            )

            embeddings = create_embeddings(
                chunks
            )

            if len(embeddings) != len(chunks):

                raise ValueError(
                    "Number of embeddings does not "
                    "match number of chunks."
                )

            # ------------------------------------------------
            # Store chunks
            # ------------------------------------------------

            page_inserted = 0
            page_skipped = 0

            for index, (
                chunk,
                embedding
            ) in enumerate(
                zip(
                    chunks,
                    embeddings
                ),
                start=1
            ):

                # --------------------------------------------
                # Validate embedding
                # --------------------------------------------

                if len(embedding) != EMBEDDING_DIMENSION:

                    raise ValueError(
                        f"Invalid embedding dimension "
                        f"for chunk {index}: "
                        f"{len(embedding)}. "
                        f"Expected "
                        f"{EMBEDDING_DIMENSION}."
                    )

                # --------------------------------------------
                # Clean chunk
                # --------------------------------------------

                chunk = chunk.strip()

                if not chunk:
                    continue

                # --------------------------------------------
                # Create content hash
                # --------------------------------------------

                chunk_hash = create_content_hash(
                    chunk
                )

                # --------------------------------------------
                # Metadata
                # --------------------------------------------

                metadata = {
                    "source_url": url,
                    "title": title,
                    "chunk_number": index,
                    "total_chunks": len(chunks),
                    "content_type": "webpage",
                    "content_hash": chunk_hash,
                }

                # --------------------------------------------
                # Convert embedding to pgvector format
                # --------------------------------------------

                vector_string = (
                    "["
                    + ",".join(
                        str(value)
                        for value in embedding
                    )
                    + "]"
                )

                # --------------------------------------------
                # Insert with duplicate protection
                # --------------------------------------------

                cursor.execute(
                    """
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
                        %s::jsonb,
                        %s::vector,
                        %s
                    )
                    ON CONFLICT (content_hash)
                    DO NOTHING
                    RETURNING id;
                    """,
                    (
                        chunk,
                        json.dumps(metadata),
                        vector_string,
                        chunk_hash,
                    )
                )

                result = cursor.fetchone()

                total_chunks += 1

                if result is None:

                    skipped_chunks += 1
                    page_skipped += 1

                else:

                    inserted_chunks += 1
                    page_inserted += 1

            # ------------------------------------------------
            # Commit current page
            # ------------------------------------------------

            conn.commit()

            print(
                f"Page stored successfully."
            )

            print(
                f"Inserted: {page_inserted}"
            )

            print(
                f"Skipped duplicates: {page_skipped}"
            )

        # ====================================================
        # FINAL SUMMARY
        # ====================================================

        print(
            "\n" + "=" * 60
        )

        print(
            "WEBSITE INGESTION COMPLETED"
        )

        print(
            "=" * 60
        )

        print(
            "Pages:",
            len(documents)
        )

        print(
            "Total chunks processed:",
            total_chunks
        )

        print(
            "New chunks inserted:",
            inserted_chunks
        )

        print(
            "Duplicate chunks skipped:",
            skipped_chunks
        )

        print(
            "=" * 60
        )

    except Exception as e:

        if conn:
            conn.rollback()

        print(
            "\nINGESTION ERROR:"
        )

        print(e)

        raise

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# MAIN
# ============================================================

def main():

    print(
        "=" * 70
    )

    print(
        "       INTEXUS FULL WEBSITE INGESTION"
    )

    print(
        "=" * 70
    )

    print(
        "\nWebsite:",
        WEBSITE_URL
    )

    print(
        "Maximum pages:",
        MAX_PAGES
    )

    print(
        "Chunk size:",
        CHUNK_SIZE
    )

    print(
        "Chunk overlap:",
        CHUNK_OVERLAP
    )

    print(
        "Embedding dimension:",
        EMBEDDING_DIMENSION
    )

    # ========================================================
    # STEP 1: CRAWL WEBSITE
    # ========================================================

    print(
        "\n" + "-" * 60
    )

    print(
        "STEP 1: Crawling website..."
    )

    print(
        "-" * 60
    )

    documents = crawl_website(
        WEBSITE_URL,
        max_pages=MAX_PAGES
    )

    print(
        "\nCrawling finished."
    )

    print(
        "Documents:",
        len(documents)
    )

    if not documents:

        print(
            "No website documents were found."
        )

        return

    # ========================================================
    # STEP 2: CHUNK + EMBEDDING + DATABASE
    # ========================================================

    print(
        "\n" + "-" * 60
    )

    print(
        "STEP 2: Processing documents..."
    )

    print(
        "-" * 60
    )

    insert_documents(
        documents
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()