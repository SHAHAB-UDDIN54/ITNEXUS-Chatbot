import time

from sentence_transformers import CrossEncoder


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_NAME = "BAAI/bge-reranker-v2-m3"

QUESTION = "What services does ITNEXUS provide?"


# ============================================================
# SAME 12 CANDIDATES
# ============================================================

DOCUMENTS = [
    """
    Home
    About
    Services
    Projects
    Blog
    Team
    Contact
    Get Started
    We Build Dynamic Solutions for Next Generation Businesses
    ITNEXUS delivers custom software, cloud solutions, AI automation,
    and enterprise cybersecurity services — engineered to power
    digital transformation.
    Our Services
    Contact Us
    ABOUT ITNEXUS
    Delivering high-profile digital experiences with absolute precision engineering.
    At ITNEXUS, we bridge the gap between complex software architecture
    and outstanding user experiences. Our core capabilities span across
    custom web apps, Cloud infrastructure engineering, and intuitive
    design system creations.
    """,

    """
    We Build Dynamic Solutions for Next Generation Businesses
    ITNEXUS delivers custom software, cloud solutions, AI automation,
    and enterprise cybersecurity services.
    Our Services
    ABOUT ITNEXUS
    ITNEXUS provides scalable and secure technology solutions for
    modern businesses.
    """,

    """
    ITNEXUS provides custom React applications, scalable cloud
    architectures, premium UI/UX, and robust system engineering
    to power global digital transformations.
    """,

    """
    ABOUT ITNEXUS
    Our Mission & Core Capability
    ITNEXUS is an elite team of full-stack engineers, cloud architects,
    and UI/UX designers specialized in building high-throughput systems
    and dynamic corporate applications.
    """,

    """
    Founded in 2021, ITNEXUS emerged from a simple observation:
    mid-to-large scale businesses often struggle with fragmented
    technologies that stall deployment speeds and compromise
    data security.
    """,

    """
    ITNEXUS specializes in custom software development, cloud
    infrastructure, artificial intelligence, cybersecurity,
    web applications, and UI/UX design.
    """,

    """
    ITNEXUS helps businesses with digital transformation by combining
    modern software architecture, cloud engineering, responsive
    interfaces, and secure systems.
    """,

    """
    Our engineering philosophy is rooted in modularity and performance.
    By unifying database systems, serverless Cloud architecture,
    and beautiful responsive interfaces under standard design systems,
    we help clients deploy features faster.
    """,

    """
    ITNEXUS develops enterprise applications and high-performance
    digital solutions for global businesses.
    """,

    """
    ITNEXUS offers software engineering services including custom
    web applications, cloud infrastructure engineering, UI/UX design,
    and enterprise technology solutions.
    """,

    """
    ITNEXUS delivers secure, scalable, and high-performance solutions
    designed around the specific requirements of businesses.
    """,

    """
    ITNEXUS works across software development, cloud technologies,
    AI automation, cybersecurity, and digital product engineering.
    """
]


# ============================================================
# LOAD MODEL
# ============================================================

print("=" * 60)
print("       INTEXUS CROSSENCODER SPEED TEST")
print("=" * 60)

print("\nLoading model:", MODEL_NAME)

model = CrossEncoder(
    MODEL_NAME,
    device="cpu",
    max_length=512
)

print("Reranker loaded successfully.")


# ============================================================
# TEST FUNCTION
# ============================================================

def test_candidates(number_of_candidates):

    selected_documents = DOCUMENTS[
        :number_of_candidates
    ]

    pairs = [
        (
            QUESTION,
            document
        )
        for document in selected_documents
    ]

    print("\n" + "-" * 60)

    print(
        f"Testing {number_of_candidates} candidates..."
    )

    start = time.perf_counter()

    scores = model.predict(
        pairs,
        batch_size=4,
        show_progress_bar=False
    )

    end = time.perf_counter()

    elapsed = end - start

    print(
        f"Candidates: {number_of_candidates}"
    )

    print(
        f"Time: {elapsed:.4f} seconds"
    )

    # Sort results
    ranked = sorted(
        zip(
            selected_documents,
            scores
        ),
        key=lambda item: float(item[1]),
        reverse=True
    )

    print("\nTop results:")

    for index, (_, score) in enumerate(
        ranked[:5],
        start=1
    ):

        print(
            f"{index}. Score: "
            f"{float(score):.4f}"
        )

    return elapsed


# ============================================================
# WARM-UP
# ============================================================

print("\nRunning warm-up...")

model.predict(
    [
        (
            QUESTION,
            DOCUMENTS[0]
        )
    ],
    batch_size=1,
    show_progress_bar=False
)

print("Warm-up completed.")


# ============================================================
# TEST 12
# ============================================================

time_12 = test_candidates(12)


# ============================================================
# TEST 8
# ============================================================

time_8 = test_candidates(8)


# ============================================================
# TEST 6
# ============================================================

time_6 = test_candidates(6)


# ============================================================
# TEST 4
# ============================================================

time_4 = test_candidates(4)


# ============================================================
# SUMMARY
# ============================================================

print("\n")
print("=" * 60)
print("CROSSENCODER TIMING SUMMARY")
print("=" * 60)

print(
    f"12 candidates: {time_12:.4f} sec"
)

print(
    f"8 candidates:  {time_8:.4f} sec"
)

print(
    f"6 candidates:  {time_6:.4f} sec"
)

print(
    f"4 candidates:  {time_4:.4f} sec"
)

print("=" * 60)