# ==========================================
# INTEXUS - Document Ingestion Preparation
# ==========================================

from datetime import datetime, timezone

from ingestion.chunker import chunk_text


def prepare_document(
    url: str,
    title: str,
    text: str,
) -> dict:
    """
    Prepare scraped webpage content
    for the INTEXUS ingestion pipeline.
    """

    if not url or not url.strip():
        raise ValueError(
            "URL is required."
        )

    if not text or not text.strip():
        raise ValueError(
            "Document text cannot be empty."
        )

    clean_text = text.strip()

    chunks = chunk_text(
        clean_text,
        chunk_size=700,
        overlap=100
    )

    document = {
        "source_url": url.strip(),
        "title": title.strip() if title else "",
        "content": clean_text,
        "content_length": len(clean_text),
        "content_type": "webpage",
        "chunks": chunks,
        "chunk_count": len(chunks),
        "ingested_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    return document


if __name__ == "__main__":

    test_document = prepare_document(
        url="https://example.com",
        title="Example Domain",
        text=(
            "Example Domain\n\n"
            "This is a test document for INTEXUS.\n\n"
            "INTEXUS provides AI-powered solutions."
        ),
    )

    print()
    print("=" * 60)
    print("       INTEXUS DOCUMENT INGESTION TEST")
    print("=" * 60)

    print(
        f"\nDocument prepared successfully!"
    )

    print(
        f"\nURL: {test_document['source_url']}"
    )

    print(
        f"Title: {test_document['title']}"
    )

    print(
        f"Content length: "
        f"{test_document['content_length']}"
    )

    print(
        f"Total chunks: "
        f"{test_document['chunk_count']}"
    )

    for index, chunk in enumerate(
        test_document["chunks"],
        start=1
    ):

        print()
        print(
            f"Chunk {index}"
        )

        print("-" * 40)

        print(chunk)

        print(
            f"Characters: {len(chunk)}"
        )