# ==========================================
# INTEXUS - Embedding Module
# ==========================================

from sentence_transformers import SentenceTransformer


# ==========================================
# CONFIGURATION
# ==========================================

MODEL_NAME = "BAAI/bge-m3"

EMBEDDING_DIMENSION = 1024

BATCH_SIZE = 16


# ==========================================
# LOAD MODEL
# ==========================================

print("=" * 60)
print("       INTEXUS LOCAL EMBEDDING MODEL")
print("=" * 60)

print("\nLoading model:", MODEL_NAME)

model = SentenceTransformer(MODEL_NAME)

print("Embedding model loaded successfully.")
print("Embedding dimension:", EMBEDDING_DIMENSION)


# ==========================================
# SINGLE TEXT EMBEDDING
# ==========================================

def create_embedding(text: str) -> list[float]:

    if not text or not text.strip():
        raise ValueError(
            "Text cannot be empty."
        )

    embedding = model.encode(
        text.strip(),
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    vector = embedding.tolist()

    if len(vector) != EMBEDDING_DIMENSION:
        raise ValueError(
            "Embedding dimension mismatch. "
            f"Expected {EMBEDDING_DIMENSION}, "
            f"got {len(vector)}."
        )

    return vector


# ==========================================
# MULTIPLE TEXT EMBEDDINGS
# ==========================================

def create_embeddings(
    texts: list[str]
) -> list[list[float]]:

    if not texts:
        return []

    # Remove empty texts
    cleaned_texts = [
        text.strip()
        for text in texts
        if text and text.strip()
    ]

    if not cleaned_texts:
        return []

    print(
        f"\nCreating embeddings for "
        f"{len(cleaned_texts)} chunks..."
    )

    embeddings = model.encode(
        cleaned_texts,
        batch_size=BATCH_SIZE,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    result = embeddings.tolist()

    # ======================================
    # VERIFY ALL VECTORS
    # ======================================

    if len(result) != len(cleaned_texts):
        raise ValueError(
            "Embedding count mismatch. "
            f"Expected {len(cleaned_texts)}, "
            f"got {len(result)}."
        )

    for index, vector in enumerate(result):

        if len(vector) != EMBEDDING_DIMENSION:

            raise ValueError(
                f"Embedding dimension mismatch "
                f"at index {index}. "
                f"Expected {EMBEDDING_DIMENSION}, "
                f"got {len(vector)}."
            )

    print(
        f"Successfully created "
        f"{len(result)} embeddings."
    )

    return result


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    print("\nTesting single embedding...")

    test_text = (
        "ITNEXUS provides AI, software "
        "development and digital solutions."
    )

    vector = create_embedding(test_text)

    print(
        "\nSingle embedding dimension:",
        len(vector)
    )

    print(
        "Expected dimension:",
        EMBEDDING_DIMENSION
    )

    print("\nTesting multiple embeddings...")

    test_texts = [
        "What services does ITNEXUS provide?",
        "Who is the CEO of ITNEXUS?",
        "Does ITNEXUS provide mobile app development?"
    ]

    vectors = create_embeddings(test_texts)

    print(
        "\nNumber of embeddings:",
        len(vectors)
    )

    for index, vector in enumerate(
        vectors,
        start=1
    ):

        print(
            f"Embedding {index}: "
            f"{len(vector)} dimensions"
        )

    print("\nEmbedding test completed successfully.")