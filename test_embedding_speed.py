import time
import torch

from ingestion.embedding import create_embedding


print("=" * 60)
print("INTEXUS BGE-M3 SPEED TEST")
print("=" * 60)

print("\nPyTorch threads:", torch.get_num_threads())
print("PyTorch interop threads:", torch.get_num_interop_threads())

questions = [
    "What services does ITNEXUS provide?",
    "Who is the CEO of ITNEXUS?",
    "Tell me about ITNEXUS."
]

for question in questions:

    print("\n" + "-" * 60)
    print("Question:", question)

    start = time.perf_counter()

    vector = create_embedding(question)

    end = time.perf_counter()

    elapsed = end - start

    print(
        f"Embedding time: {elapsed:.4f} seconds"
    )

    print(
        "Vector dimensions:",
        len(vector)
    )

print("\n" + "=" * 60)
print("TEST COMPLETED")
print("=" * 60)