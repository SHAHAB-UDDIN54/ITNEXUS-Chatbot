import os
import sys
import re
import time

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)


from ingestion.embedding import create_embedding
from database.connection import get_db_connection

from sentence_transformers import CrossEncoder

import torch


# ============================================================
# SETTINGS
# ============================================================

DEFAULT_TOP_K = 5

# Semantic search candidates
SEMANTIC_CANDIDATES = 40

# Maximum candidates after combining semantic + keyword search
MAX_COMBINED_CANDIDATES = 40

# IMPORTANT:
# Only these candidates go through the heavy reranker.
RERANK_CANDIDATES = 12

# Final results
FINAL_TOP_K = 5

# Minimum semantic similarity
SIMILARITY_THRESHOLD = 0.30


# ============================================================
# RERANKER
# ============================================================

print("=" * 60)
print("       INTEXUS RERANKER")
print("=" * 60)

RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"

if torch.cuda.is_available():
    RERANKER_DEVICE = "cuda"
else:
    RERANKER_DEVICE = "cpu"

print(
    f"Loading reranker: {RERANKER_MODEL}"
)

print(
    f"Reranker device: {RERANKER_DEVICE}"
)

reranker = CrossEncoder(
    RERANKER_MODEL,
    device=RERANKER_DEVICE,
    max_length=512
)

print("Reranker loaded successfully.")
print("=" * 60)


# ============================================================
# KEYWORD EXTRACTION
# ============================================================

STOP_WORDS = {
    "what",
    "which",
    "who",
    "when",
    "where",
    "why",
    "how",
    "does",
    "did",
    "has",
    "have",
    "is",
    "are",
    "was",
    "were",
    "the",
    "a",
    "an",
    "of",
    "to",
    "for",
    "from",
    "in",
    "on",
    "at",
    "by",
    "with",
    "and",
    "or",
    "it",
    "this",
    "that",
    "these",
    "those",
    "me",
    "tell",
    "about",
    "can",
    "could",
    "would",
    "please",
}


def extract_keywords(question: str):

    words = re.findall(
        r"[A-Za-z0-9]+",
        question.lower()
    )

    keywords = [
        word
        for word in words
        if len(word) >= 3
        and word not in STOP_WORDS
    ]

    return list(dict.fromkeys(keywords))


# ============================================================
# DATABASE SEARCH
# ============================================================

def search_similar_chunks(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    similarity_threshold: float = SIMILARITY_THRESHOLD
):

    # ========================================================
    # TOTAL TIMER
    # ========================================================

    total_start = time.perf_counter()

    if not question or not question.strip():
        raise ValueError(
            "Question cannot be empty."
        )

    if top_k <= 0:
        raise ValueError(
            "top_k must be greater than 0."
        )

    question = question.strip()

    print("\n" + "=" * 60)
    print("INTEXUS RETRIEVAL TIMING TEST")
    print("=" * 60)

    print(f"Question: {question}")

    # ========================================================
    # 1. CREATE QUESTION EMBEDDING
    # ========================================================

    print("\nCreating question embedding...")

    embedding_start = time.perf_counter()

    question_embedding = create_embedding(
        question
    )

    embedding_end = time.perf_counter()

    embedding_time = embedding_end - embedding_start

    print(
        f"Embedding time: "
        f"{embedding_time:.4f} seconds"
    )

    vector_string = (
        "["
        + ",".join(
            str(value)
            for value in question_embedding
        )
        + "]"
    )

    conn = None
    cursor = None

    try:

        # ====================================================
        # DATABASE CONNECTION
        # ====================================================

        db_start = time.perf_counter()

        conn = get_db_connection()
        cursor = conn.cursor()

        db_end = time.perf_counter()

        db_connection_time = db_end - db_start

        print(
            f"Database connection time: "
            f"{db_connection_time:.4f} seconds"
        )

        # ====================================================
        # 2. SEMANTIC SEARCH
        # ====================================================

        semantic_query = """
            SELECT
                id,
                content,
                metadata,
                1 - (
                    embedding <=> %s::vector
                ) AS similarity
            FROM document_embeddings
            ORDER BY
                embedding <=> %s::vector
            LIMIT %s;
        """

        semantic_start = time.perf_counter()

        cursor.execute(
            semantic_query,
            (
                vector_string,
                vector_string,
                SEMANTIC_CANDIDATES,
            )
        )

        semantic_rows = cursor.fetchall()

        semantic_end = time.perf_counter()

        semantic_time = semantic_end - semantic_start

        print(
            f"Semantic candidates: "
            f"{len(semantic_rows)}"
        )

        print(
            f"Semantic search time: "
            f"{semantic_time:.4f} seconds"
        )

        # ====================================================
        # 3. KEYWORD SEARCH
        # ====================================================

        keyword_start = time.perf_counter()

        keywords = extract_keywords(question)

        keyword_rows = []

        if keywords:

            conditions = []
            parameters = []

            for keyword in keywords:

                conditions.append(
                    """
                    content ILIKE %s
                    OR CAST(metadata AS TEXT) ILIKE %s
                    """
                )

                pattern = f"%{keyword}%"

                parameters.extend([
                    pattern,
                    pattern,
                ])

            keyword_query = f"""
                SELECT DISTINCT
                    id,
                    content,
                    metadata,
                    0.0 AS similarity
                FROM document_embeddings
                WHERE
                    {" OR ".join(conditions)}
                LIMIT 30;
            """

            cursor.execute(
                keyword_query,
                parameters
            )

            keyword_rows = cursor.fetchall()

        keyword_end = time.perf_counter()

        keyword_time = keyword_end - keyword_start

        print(
            f"Keyword candidates: "
            f"{len(keyword_rows)}"
        )

        print(
            f"Keyword search time: "
            f"{keyword_time:.4f} seconds"
        )

        # ====================================================
        # 4. COMBINE CANDIDATES
        # ====================================================

        combine_start = time.perf_counter()

        combined = {}

        for row in semantic_rows:

            row_id = row[0]

            similarity = float(row[3])

            if similarity >= similarity_threshold:

                combined[row_id] = row

        for row in keyword_rows:

            row_id = row[0]

            if row_id not in combined:

                combined[row_id] = row

        combined_rows = list(
            combined.values()
        )

        combine_end = time.perf_counter()

        combine_time = combine_end - combine_start

        print(
            f"Combined candidates: "
            f"{len(combined_rows)}"
        )

        print(
            f"Candidate combination time: "
            f"{combine_time:.4f} seconds"
        )

        # ====================================================
        # 5. PRE-SORT
        # ====================================================

        presort_start = time.perf_counter()

        combined_rows.sort(
            key=lambda row: float(row[3]),
            reverse=True
        )

        combined_rows = combined_rows[
            :MAX_COMBINED_CANDIDATES
        ]

        presort_end = time.perf_counter()

        presort_time = presort_end - presort_start

        print(
            f"Pre-sort time: "
            f"{presort_time:.4f} seconds"
        )

        # ====================================================
        # 6. SELECT ONLY TOP 12 FOR RERANKING
        # ====================================================

        rerank_rows = combined_rows[
            :RERANK_CANDIDATES
        ]

        print(
            f"Candidates sent to reranker: "
            f"{len(rerank_rows)}"
        )

        if not rerank_rows:

            print(
                "No relevant candidates found."
            )

            total_time = (
                time.perf_counter()
                - total_start
            )

            print(
                f"\nTOTAL RETRIEVAL TIME: "
                f"{total_time:.4f} seconds"
            )

            return []

        # ====================================================
        # 7. CROSS-ENCODER RERANKING
        # ====================================================

        pairs = [
            (
                question,
                row[1]
            )
            for row in rerank_rows
        ]

        print(
            "\nRunning CrossEncoder reranker..."
        )

        reranker_start = time.perf_counter()

        rerank_scores = reranker.predict(
            pairs,
            batch_size=4,
            show_progress_bar=False
        )

        reranker_end = time.perf_counter()

        reranker_time = (
            reranker_end
            - reranker_start
        )

        print(
            f"CrossEncoder reranking time: "
            f"{reranker_time:.4f} seconds"
        )

        # ====================================================
        # 8. BUILD RERANKED RESULTS
        # ====================================================

        ranking_start = time.perf_counter()

        reranked = []

        for row, score in zip(
            rerank_rows,
            rerank_scores
        ):

            reranked.append(
                (
                    row[0],
                    row[1],
                    row[2],
                    float(score)
                )
            )

        # ====================================================
        # 9. SORT BY RERANK SCORE
        # ====================================================

        reranked.sort(
            key=lambda row: row[3],
            reverse=True
        )

        final_results = reranked[
            :top_k
        ]

        ranking_end = time.perf_counter()

        ranking_time = (
            ranking_end
            - ranking_start
        )

        print(
            f"Final ranking time: "
            f"{ranking_time:.4f} seconds"
        )

        print(
            f"\nFinal chunks returned: "
            f"{len(final_results)}"
        )

        # ====================================================
        # 10. TOTAL TIME
        # ====================================================

        total_end = time.perf_counter()

        total_time = (
            total_end
            - total_start
        )

        print("\n" + "=" * 60)
        print("TIMING SUMMARY")
        print("=" * 60)

        print(
            f"Embedding:              "
            f"{embedding_time:.4f} sec"
        )

        print(
            f"DB connection:           "
            f"{db_connection_time:.4f} sec"
        )

        print(
            f"Semantic search:         "
            f"{semantic_time:.4f} sec"
        )

        print(
            f"Keyword search:          "
            f"{keyword_time:.4f} sec"
        )

        print(
            f"Candidate combination:   "
            f"{combine_time:.4f} sec"
        )

        print(
            f"Pre-sort:                "
            f"{presort_time:.4f} sec"
        )

        print(
            f"CrossEncoder reranking:  "
            f"{reranker_time:.4f} sec"
        )

        print(
            f"Final ranking:           "
            f"{ranking_time:.4f} sec"
        )

        print("-" * 60)

        print(
            f"TOTAL RETRIEVAL TIME:    "
            f"{total_time:.4f} sec"
        )

        print("=" * 60)

        # ====================================================
        # 11. TOP RESULTS
        # ====================================================

        print(
            "\nTop reranked results:"
        )

        for row in final_results:

            print(
                f"ID: {row[0]} | "
                f"Rerank score: "
                f"{row[3]:.4f}"
            )

        return final_results

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# TERMINAL TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("       INTEXUS RETRIEVER TEST")
    print("=" * 60)

    question = input(
        "\nEnter your question: "
    ).strip()

    if question:

        results = search_similar_chunks(
            question
        )

        print("\nRESULTS:")
        print("-" * 60)

        for result in results:

            print(
                f"\nID: {result[0]}"
            )

            print(
                f"Rerank score: "
                f"{float(result[3]):.4f}"
            )

            print(
                "\nContent:"
            )

            print(
                result[1][:1500]
            )

            print("-" * 60)