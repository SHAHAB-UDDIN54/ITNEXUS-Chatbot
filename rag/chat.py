import os
import sys


PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:

    sys.path.append(
        PROJECT_ROOT
    )


from rag.retriever import (
    search_similar_chunks
)

from rag.generator import (
    generate_answer
)


def ask_question(
    question: str
) -> str:

    if not question or not question.strip():

        return (
            "Please enter a question."
        )

    question = question.strip()

    print(
        "\nSearching complete knowledge base..."
    )

    results = search_similar_chunks(
        question,
        top_k=5,
        similarity_threshold=0.55
    )

    if not results:

        return (
            "Sorry, I could not find "
            "sufficiently relevant information "
            "in the ITNEXUS knowledge base."
        )

    context_parts = []

    for result in results:

        content = result[1]

        metadata = result[2]

        similarity = float(
            result[3]
        )

        source_url = metadata.get(
            "source_url",
            ""
        )

        title = metadata.get(
            "title",
            "Unknown"
        )

        chunk_number = metadata.get(
            "chunk_number",
            ""
        )

        context_parts.append(
            f"""
SOURCE TITLE:
{title}

SOURCE URL:
{source_url}

CHUNK:
{chunk_number}

SIMILARITY:
{similarity:.4f}

CONTENT:
{content}
"""
        )

    context = "\n\n".join(
        context_parts
    )

    print(
        f"\nUsing {len(results)} "
        "relevant chunks."
    )

    print(
        "Generating answer..."
    )

    return generate_answer(
        question=question,
        context=context
    )


def main():

    print("=" * 60)

    print(
        "          ITNEXUS RAG CHATBOT"
    )

    print("=" * 60)

    print(
        "\nAsk any question about "
        "the indexed website."
    )

    print(
        "Type 'exit' to stop.\n"
    )

    while True:

        try:

            question = input(
                "You: "
            ).strip()

            if question.lower() in (
                "exit",
                "quit",
                "q",
            ):

                print(
                    "\nGoodbye!"
                )

                break

            if not question:
                continue

            print(
                "\n" + "-" * 60
            )

            answer = ask_question(
                question
            )

            print(
                "\nITNEXUS Assistant:"
            )

            print(
                answer
            )

            print(
                "\n" + "-" * 60
            )

        except KeyboardInterrupt:

            print(
                "\n\nGoodbye!"
            )

            break

        except Exception as e:

            print(
                "\nCHAT ERROR:"
            )

            print(e)


if __name__ == "__main__":

    main()