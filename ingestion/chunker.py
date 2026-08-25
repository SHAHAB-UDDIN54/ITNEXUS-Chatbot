# ==========================================
# INTEXUS - Text Chunker
# ==========================================

import re


def clean_text(text: str) -> str:
    """
    Clean scraped webpage text while preserving
    meaningful sentence and paragraph structure.
    """

    if not text or not text.strip():
        return ""

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove excessive spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def chunk_text(
    text: str,
    chunk_size: int = 800,
    overlap: int = 120
) -> list[str]:
    """
    Split text into overlapping semantic chunks.

    chunk_size:
        Approximate maximum characters per chunk.

    overlap:
        Characters shared between chunks.

    The function attempts to split at:
        1. Paragraph boundaries
        2. Sentence boundaries
        3. Word boundaries
        4. Character boundary as final fallback
    """

    if not text or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError(
            "chunk_size must be greater than 0."
        )

    if overlap < 0:
        raise ValueError(
            "overlap cannot be negative."
        )

    if overlap >= chunk_size:
        raise ValueError(
            "overlap must be smaller than chunk_size."
        )

    text = clean_text(text)

    if not text:
        return []

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        target_end = min(
            start + chunk_size,
            text_length
        )

        # If this is the final chunk
        if target_end >= text_length:

            chunk = text[start:].strip()

            if chunk:
                chunks.append(chunk)

            break

        # --------------------------------------------------
        # Try paragraph boundary
        # --------------------------------------------------

        paragraph_break = text.rfind(
            "\n\n",
            start,
            target_end
        )

        if paragraph_break > start:

            end = paragraph_break

        else:

            # --------------------------------------------------
            # Try sentence boundary
            # --------------------------------------------------

            sentence_matches = list(
                re.finditer(
                    r"[.!?](?:\s+|$)",
                    text[start:target_end]
                )
            )

            if sentence_matches:

                last_match = sentence_matches[-1]

                end = (
                    start
                    + last_match.end()
                )

            else:

                # --------------------------------------------------
                # Try word boundary
                # --------------------------------------------------

                space_position = text.rfind(
                    " ",
                    start,
                    target_end
                )

                if space_position > start:

                    end = space_position

                else:

                    # --------------------------------------------------
                    # Final fallback
                    # --------------------------------------------------

                    end = target_end

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        # --------------------------------------------------
        # Move forward with overlap
        # --------------------------------------------------

        next_start = end - overlap

        if next_start <= start:
            next_start = end

        start = next_start

    return chunks


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    test_text = """
    INTEXUS provides custom web application development.

    The company develops tailored React and cloud solutions
    engineered for high performance, security, and scalability.

    INTEXUS also provides UI/UX and brand design services.

    The company offers mobile app development for iOS and
    Android platforms with modern user experiences.

    Namos Khan is the CEO of ITNEXUS and leads innovation
    through AI, custom software, and digital solutions.
    """

    chunks = chunk_text(
        test_text,
        chunk_size=250,
        overlap=50
    )

    print("\n")
    print("=" * 60)
    print("             INTEXUS CHUNKING TEST")
    print("=" * 60)

    print("\nTotal chunks:", len(chunks))

    for index, chunk in enumerate(
        chunks,
        start=1
    ):

        print("\n" + "-" * 60)
        print(f"Chunk {index}")
        print("-" * 60)

        print(chunk)

        print(
            f"\nCharacters: {len(chunk)}"
        )