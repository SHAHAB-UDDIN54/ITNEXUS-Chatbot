# ============================================================
# INTEXUS - FAST HYBRID RAG RETRIEVER
# Semantic Search + Keyword Search + Admin Answer Ranking
# ============================================================

import os
import sys
import time
import re


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ============================================================
# IMPORTS
# ============================================================

from ingestion.embedding import create_embedding
from database.connection import get_db_connection


# ============================================================
# CONFIGURATION
# ============================================================

DEFAULT_TOP_K = 5

SEMANTIC_LIMIT = 40
KEYWORD_LIMIT = 30

SEMANTIC_WEIGHT = 0.70
KEYWORD_WEIGHT = 0.30

# Admin answers should be preferred only when
# the stored question is strongly related.
ADMIN_ANSWER_BOOST = 0.08

# Small boost for project/application related content.
PORTFOLIO_BOOST = 0.03

# Minimum score required for a result to enter
# the final RAG context.
MIN_HYBRID_SCORE = 0.35

# Very weak results should never be sent to the LLM.
MIN_SEMANTIC_SCORE = 0.25


# ============================================================
# STOP WORDS
# ============================================================

STOP_WORDS = {
    "the",
    "is",
    "are",
    "was",
    "were",
    "what",
    "who",
    "when",
    "where",
    "why",
    "how",
    "does",
    "do",
    "did",
    "can",
    "could",
    "would",
    "should",
    "of",
    "to",
    "in",
    "on",
    "for",
    "and",
    "or",
    "a",
    "an",
    "at",
    "by",
    "from",
    "with",
    "about",
    "currently",
    "please",
    "tell",
    "me",
    "give",
    "show",
    "explain",
    "please",
    "its",
    "it",
}


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(text):
    """
    Normalize text for reliable keyword comparison.
    """

    if not text:
        return ""

    text = str(text).lower()

    # Keep letters, numbers and spaces.
    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text
    )

    # Remove repeated spaces.
    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# ============================================================
# QUESTION WORD EXTRACTION
# ============================================================

def extract_question_words(question):
    """
    Extract meaningful words from a question.
    """

    normalized = normalize_text(question)

    words = {
        word
        for word in normalized.split()
        if len(word) >= 3
        and word not in STOP_WORDS
    }

    return words


# ============================================================
# QUESTION SIMILARITY
# ============================================================

def calculate_question_word_similarity(
    question,
    stored_question
):
    """
    Calculate keyword overlap between the user's question
    and an Admin Answer's original stored question.

    This is intentionally based on the QUESTION only,
    not the entire admin answer.
    """

    question_words = extract_question_words(
        question
    )

    stored_words = extract_question_words(
        stored_question
    )

    if not question_words or not stored_words:
        return 0.0

    matched_words = (
        question_words
        & stored_words
    )

    return (
        len(matched_words)
        / len(question_words)
    )


# ============================================================
# ADMIN ANSWER BOOST
# ============================================================

def calculate_admin_answer_boost(
    question,
    content,
    metadata
):
    """
    Give a controlled boost to Admin Answers.

    IMPORTANT:
    The boost is based on the stored original question
    whenever available.

    This prevents a generic word such as "INTEXUS" from
    incorrectly making an Admin Answer rank above a much
    more relevant website document.
    """

    if not isinstance(metadata, dict):
        return 0.0

    content_type = str(
        metadata.get(
            "content_type",
            ""
        )
    ).lower()

    if content_type != "admin_answer":
        return 0.0

    # --------------------------------------------------------
    # Prefer original stored question
    # --------------------------------------------------------

    stored_question = metadata.get(
        "question",
        ""
    )

    if stored_question:

        match_ratio = (
            calculate_question_word_similarity(
                question,
                stored_question
            )
        )

    else:

        # Backward compatibility for old Admin Answers
        # that do not yet contain metadata["question"].

        match_ratio = (
            calculate_question_word_similarity(
                question,
                content
            )
        )

    # --------------------------------------------------------
    # Strong question match
    # --------------------------------------------------------

    if match_ratio >= 0.80:
        return ADMIN_ANSWER_BOOST

    # --------------------------------------------------------
    # Medium match
    # --------------------------------------------------------

    if match_ratio >= 0.60:
        return 0.04

    # --------------------------------------------------------
    # Weak match
    # --------------------------------------------------------

    return 0.0


# ============================================================
# PORTFOLIO BOOST
# ============================================================

def calculate_portfolio_boost(
    question,
    content
):
    """
    Small boost for project/application related content.
    """

    question_words = extract_question_words(
        question
    )

    content_text = normalize_text(
        content
    )

    portfolio_words = {
        "project",
        "projects",
        "application",
        "applications",
        "deployment",
        "deployments",
        "built",
        "developed",
        "client",
        "clients",
        "portfolio",
        "solution",
        "solutions",
    }

    matched = (
        question_words
        & portfolio_words
    )

    if not matched:
        return 0.0

    for word in matched:

        if word in content_text:
            return PORTFOLIO_BOOST

    return 0.0


# ============================================================
# SEMANTIC SEARCH
# ============================================================

def semantic_search(
    question_embedding,
    limit=SEMANTIC_LIMIT
):
    """
    Search document_embeddings using pgvector cosine distance.
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()

        cursor = conn.cursor()

        vector_string = (
            "["
            + ",".join(
                str(float(value))
                for value in question_embedding
            )
            + "]"
        )

        sql = """
            SELECT
                id,
                content,
                metadata,
                1 - (embedding <=> %s::vector)
                    AS semantic_score
            FROM document_embeddings
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT %s;
        """

        cursor.execute(
            sql,
            (
                vector_string,
                vector_string,
                limit
            )
        )

        rows = cursor.fetchall()

        results = []

        for row in rows:

            try:
                semantic_score = float(
                    row[3]
                )
            except (
                TypeError,
                ValueError
            ):
                semantic_score = 0.0

            results.append(
                {
                    "id": row[0],
                    "content": row[1],
                    "metadata": row[2],
                    "semantic_score": semantic_score
                }
            )

        return results

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# KEYWORD SEARCH
# ============================================================

def keyword_search(
    question,
    limit=KEYWORD_LIMIT
):
    """
    Search document content using meaningful question words.
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()

        cursor = conn.cursor()

        question_words = extract_question_words(
            question
        )

        if not question_words:
            return []

        conditions = []

        params = []

        for word in question_words:

            conditions.append(
                "LOWER(content) LIKE %s"
            )

            params.append(
                f"%{word}%"
            )

        where_clause = " OR ".join(
            conditions
        )

        sql = f"""
            SELECT
                id,
                content,
                metadata
            FROM document_embeddings
            WHERE {where_clause}
            LIMIT %s;
        """

        params.append(limit)

        cursor.execute(
            sql,
            tuple(params)
        )

        rows = cursor.fetchall()

        results = []

        for row in rows:

            results.append(
                {
                    "id": row[0],
                    "content": row[1],
                    "metadata": row[2]
                }
            )

        return results

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# KEYWORD SCORE
# ============================================================

def calculate_keyword_score(
    question,
    content
):
    """
    Calculate meaningful keyword overlap.

    Example:

    Question:
        What is INTEXUS?

    Meaningful word:
        intexus

    If the content contains INTEXUS,
    it receives keyword relevance.
    """

    question_words = extract_question_words(
        question
    )

    content_words = extract_question_words(
        content
    )

    if not question_words:
        return 0.0

    matched_words = (
        question_words
        & content_words
    )

    return (
        len(matched_words)
        / len(question_words)
    )


# ============================================================
# MERGE SEARCH RESULTS
# ============================================================

def merge_results(
    semantic_results,
    keyword_results
):
    """
    Merge semantic and keyword candidates by document ID.
    """

    combined = {}

    # --------------------------------------------------------
    # Semantic results
    # --------------------------------------------------------

    for item in semantic_results:

        item_id = item.get("id")

        if item_id is None:
            continue

        combined[item_id] = {
            "id": item_id,
            "content": item.get(
                "content",
                ""
            ),
            "metadata": item.get(
                "metadata",
                {}
            ),
            "semantic_score": float(
                item.get(
                    "semantic_score",
                    0.0
                )
            ),
            "keyword_score": 0.0
        }

    # --------------------------------------------------------
    # Keyword results
    # --------------------------------------------------------

    for item in keyword_results:

        item_id = item.get("id")

        if item_id is None:
            continue

        if item_id not in combined:

            combined[item_id] = {
                "id": item_id,
                "content": item.get(
                    "content",
                    ""
                ),
                "metadata": item.get(
                    "metadata",
                    {}
                ),
                "semantic_score": 0.0,
                "keyword_score": 0.0
            }

    return combined


# ============================================================
# FAST HYBRID SEARCH
# ============================================================

def search_similar_chunks(
    question,
    top_k=DEFAULT_TOP_K
):
    """
    Main hybrid retrieval function.

    Pipeline:

        Question
            ↓
        Local embedding
            ↓
        Semantic search
            +
        Keyword search
            ↓
        Hybrid scoring
            ↓
        Admin Answer boost
            ↓
        Relevance threshold
            ↓
        Top K context chunks
    """

    print()
    print("=" * 60)
    print("INTEXUS FAST HYBRID RETRIEVER")
    print("=" * 60)

    print(
        "Question:",
        question
    )

    total_start = time.time()

    # ========================================================
    # CREATE QUESTION EMBEDDING
    # ========================================================

    print()
    print("Creating question embedding...")

    embedding_start = time.time()

    question_embedding = create_embedding(
        question
    )

    embedding_time = (
        time.time()
        - embedding_start
    )

    print(
        f"Embedding time: "
        f"{embedding_time:.4f} sec"
    )

    # ========================================================
    # SEMANTIC SEARCH
    # ========================================================

    semantic_start = time.time()

    semantic_results = semantic_search(
        question_embedding,
        SEMANTIC_LIMIT
    )

    semantic_time = (
        time.time()
        - semantic_start
    )

    print(
        f"Semantic candidates: "
        f"{len(semantic_results)}"
    )

    print(
        f"Semantic search time: "
        f"{semantic_time:.4f} sec"
    )

    # ========================================================
    # KEYWORD SEARCH
    # ========================================================

    keyword_start = time.time()

    keyword_results = keyword_search(
        question,
        KEYWORD_LIMIT
    )

    keyword_time = (
        time.time()
        - keyword_start
    )

    print(
        f"Keyword candidates: "
        f"{len(keyword_results)}"
    )

    print(
        f"Keyword search time: "
        f"{keyword_time:.4f} sec"
    )

    # ========================================================
    # MERGE
    # ========================================================

    combined = merge_results(
        semantic_results,
        keyword_results
    )

    print(
        f"Combined candidates: "
        f"{len(combined)}"
    )

    # ========================================================
    # SCORE RESULTS
    # ========================================================

    scored_results = []

    for item in combined.values():

        content = item.get(
            "content",
            ""
        )

        metadata = item.get(
            "metadata",
            {}
        )

        semantic_score = float(
            item.get(
                "semantic_score",
                0.0
            )
        )

        # ----------------------------------------------------
        # Keyword score
        # ----------------------------------------------------

        keyword_score = (
            calculate_keyword_score(
                question,
                content
            )
        )

        # ----------------------------------------------------
        # Base hybrid score
        # ----------------------------------------------------

        hybrid_score = (
            semantic_score
            * SEMANTIC_WEIGHT
            +
            keyword_score
            * KEYWORD_WEIGHT
        )

        # ----------------------------------------------------
        # Admin Answer boost
        # ----------------------------------------------------

        admin_boost = (
            calculate_admin_answer_boost(
                question,
                content,
                metadata
            )
        )

        hybrid_score += admin_boost

        # ----------------------------------------------------
        # Portfolio boost
        # ----------------------------------------------------

        portfolio_boost = (
            calculate_portfolio_boost(
                question,
                content
            )
        )

        hybrid_score += portfolio_boost

        # ----------------------------------------------------
        # Store scores
        # ----------------------------------------------------

        item["keyword_score"] = keyword_score

        item["hybrid_score"] = hybrid_score

        item["admin_answer_boost"] = (
            admin_boost
        )

        item["portfolio_boost"] = (
            portfolio_boost
        )

        scored_results.append(
            item
        )

    # ========================================================
    # SORT
    # ========================================================

    scored_results.sort(
        key=lambda item: item.get(
            "hybrid_score",
            0.0
        ),
        reverse=True
    )

    # ========================================================
    # FILTER + FINAL TOP K
    # ========================================================

    final_results = []

    for item in scored_results:

        hybrid_score = float(
            item.get(
                "hybrid_score",
                0.0
            )
        )

        semantic_score = float(
            item.get(
                "semantic_score",
                0.0
            )
        )

        # ----------------------------------------------------
        # Skip extremely weak semantic candidates
        # ----------------------------------------------------

        if (
            semantic_score < MIN_SEMANTIC_SCORE
            and
            hybrid_score < MIN_HYBRID_SCORE
        ):
            continue

        # ----------------------------------------------------
        # Skip weak hybrid candidates
        # ----------------------------------------------------

        if hybrid_score < MIN_HYBRID_SCORE:
            continue

        final_results.append(
            {
                "id": item["id"],

                "content": item["content"],

                "metadata": item["metadata"],

                "similarity": round(
                    hybrid_score,
                    4
                ),

                "semantic_score": round(
                    semantic_score,
                    4
                ),

                "keyword_score": round(
                    item["keyword_score"],
                    4
                ),

                "admin_answer_boost": round(
                    item["admin_answer_boost"],
                    4
                ),

                "portfolio_boost": round(
                    item["portfolio_boost"],
                    4
                )
            }
        )

        if len(final_results) >= top_k:
            break

    # ========================================================
    # TIMING
    # ========================================================

    total_time = (
        time.time()
        - total_start
    )

    print()
    print("=" * 60)
    print("FAST RETRIEVAL TIMING")
    print("=" * 60)

    print(
        f"Embedding:              "
        f"{embedding_time:.4f} sec"
    )

    print(
        f"Semantic search:        "
        f"{semantic_time:.4f} sec"
    )

    print(
        f"Keyword search:         "
        f"{keyword_time:.4f} sec"
    )

    print(
        f"TOTAL RETRIEVAL TIME:   "
        f"{total_time:.4f} sec"
    )

    print("=" * 60)

    print(
        f"Final chunks returned: "
        f"{len(final_results)}"
    )

    # ========================================================
    # DEBUG OUTPUT
    # ========================================================

    print()
    print("=" * 60)
    print("TOP HYBRID RESULTS")
    print("=" * 60)

    if not final_results:

        print(
            "No results passed the relevance threshold."
        )

    else:

        for item in final_results:

            metadata = item.get(
                "metadata",
                {}
            )

            print(
                f"ID: {item['id']} "
                f"| Hybrid: {item['similarity']} "
                f"| Semantic: {item['semantic_score']} "
                f"| Keyword: {item['keyword_score']} "
                f"| Admin Boost: "
                f"{item['admin_answer_boost']} "
                f"| Title: "
                f"{metadata.get('title', '')}"
            )

    print("=" * 60)

    return final_results


# ============================================================
# TERMINAL TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("       INTEXUS LOCAL EMBEDDING MODEL")
    print("=" * 60)

    print(
        "Loading model: BAAI/bge-m3"
    )

    try:

        create_embedding(
            "INTEXUS initialization test"
        )

        print(
            "Embedding model loaded successfully."
        )

    except Exception as error:

        print(
            "Failed to load embedding model:"
        )

        print(error)

        sys.exit(1)

    print("=" * 60)
    print("       INTEXUS FAST RETRIEVER TEST")
    print("=" * 60)

    question = input(
        "\nEnter your question: "
    ).strip()

    if not question:

        print(
            "No question entered."
        )

        sys.exit(0)

    results = search_similar_chunks(
        question,
        top_k=DEFAULT_TOP_K
    )

    print()
    print("RESULTS:")
    print("-" * 60)

    if not results:

        print(
            "No relevant results found."
        )

    else:

        for item in results:

            print()
            print(
                f"ID: {item['id']}"
            )

            print(
                f"Hybrid score: "
                f"{item['similarity']}"
            )

            print(
                f"Semantic score: "
                f"{item['semantic_score']}"
            )

            print(
                f"Keyword score: "
                f"{item['keyword_score']}"
            )

            print(
                f"Admin answer boost: "
                f"{item['admin_answer_boost']}"
            )

            print(
                f"Portfolio boost: "
                f"{item['portfolio_boost']}"
            )

            print()
            print(
                "Title:",
                item["metadata"].get(
                    "title",
                    ""
                )
            )

            print()
            print("Content:")

            print(
                item["content"]
            )

            print("-" * 60)