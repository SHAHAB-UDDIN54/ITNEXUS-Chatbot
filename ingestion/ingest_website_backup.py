import sys
import os
import hashlib
import json

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from crawler.crawler import crawl_website

from ingestion.chunker import chunk_text

from ingestion.embedding import (
    create_embeddings
)

from database.connection import (
    get_db_connection
)


WEBSITE_URL = (
    "https://itnexus.org/"
)

MAX_PAGES = 1000

CHUNK_SIZE = 800

CHUNK_OVERLAP = 120


def content_hash(
    text: str
) -> str:

    return hashlib.sha256(
        text.encode(
            "utf-8"
        )
    ).hexdigest()


def insert_documents(
    documents: list[dict]
):

    if not documents:

        print(
            "No documents to insert."
        )

        return

    conn = get_db_connection()

    cursor = conn.cursor()

    total_chunks = 0

    try:

        for page_number, document in enumerate(
            documents,
            start=1
        ):

            url = document[
                "url"
            ]

            title = document.get(
                "title",
                ""
            )

            text = document.get(
                "text",
                ""
            )

            if not text.strip():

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

            # ---------------------------------------
            # Create embeddings in batch
            # ---------------------------------------

            embeddings = create_embeddings(
                chunks
            )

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

                metadata = {
                    "source_url": url,
                    "title": title,
                    "chunk_number": index,
                    "total_chunks":
                        len(chunks),
                    "content_type":
                        "webpage",
                    "content_hash":
                        content_hash(
                            chunk
                        ),
                }

                vector_string = (
                    "["
                    + ",".join(
                        str(value)
                        for value in embedding
                    )
                    + "]"
                )

                cursor.execute(
                    """
                    INSERT INTO document_embeddings
                    (
                        content,
                        metadata,
                        embedding
                    )
                    VALUES
                    (
                        %s,
                        %s::jsonb,
                        %s::vector
                    );
                    """,
                    (
                        chunk,
                        json.dumps(
                            metadata
                        ),
                        vector_string,
                    )
                )

                total_chunks += 1

            conn.commit()

            print(
                "Page stored successfully."
            )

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
            "Total chunks:",
            total_chunks
        )

    except Exception:

        conn.rollback()

        raise

    finally:

        cursor.close()
        conn.close()


def main():

    print("=" * 70)

    print(
        "       INTEXUS FULL WEBSITE INGESTION"
    )

    print("=" * 70)

    print(
        "\nWebsite:",
        WEBSITE_URL
    )

    print(
        "Maximum pages:",
        MAX_PAGES
    )

    # ------------------------------------------
    # STEP 1: Crawl complete website
    # ------------------------------------------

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

    # ------------------------------------------
    # STEP 2: Store all chunks + embeddings
    # ------------------------------------------

    insert_documents(
        documents
    )


if __name__ == "__main__":

    main()