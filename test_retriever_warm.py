# ============================================================
# INTEXUS - WARM RETRIEVER PERFORMANCE TEST
# ============================================================

import time

from rag.retriever import search_similar_chunks


QUESTIONS = [
    "What services does ITNEXUS provide?",
    "Who is the CEO of ITNEXUS?",
    "What platforms has ITNEXUS built?",
    "Tell me about ITNEXUS.",
]


print("=" * 60)
print("       INTEXUS WARM RETRIEVER TEST")
print("=" * 60)

print("\nModels are loaded once.")
print("Multiple questions will run in the same Python process.")


results_summary = []


for index, question in enumerate(
    QUESTIONS,
    start=1
):

    print("\n")
    print("#" * 60)
    print(f"QUESTION {index}")
    print("#" * 60)

    print("Question:", question)

    start = time.perf_counter()

    try:

        results = search_similar_chunks(
            question
        )

        end = time.perf_counter()

        total_time = end - start

        print("\nWARM TEST RESULT")
        print("-" * 60)

        print(
            f"Question {index} total time: "
            f"{total_time:.4f} sec"
        )

        print(
            f"Returned chunks: "
            f"{len(results)}"
        )

        results_summary.append(
            (
                index,
                question,
                total_time,
                len(results)
            )
        )

    except Exception as error:

        end = time.perf_counter()

        total_time = end - start

        print("\nERROR")
        print("-" * 60)

        print(
            f"Question {index} failed "
            f"after {total_time:.4f} sec"
        )

        print(error)

        results_summary.append(
            (
                index,
                question,
                total_time,
                0
            )
        )


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n")
print("=" * 60)
print("       WARM RETRIEVER FINAL SUMMARY")
print("=" * 60)

for (
    index,
    question,
    total_time,
    result_count
) in results_summary:

    print(
        f"\nQ{index}: "
        f"{total_time:.4f} sec | "
        f"Results: {result_count}"
    )

    print(
        f"    {question}"
    )

print("\n" + "=" * 60)
print("WARM TEST COMPLETED")
print("=" * 60)