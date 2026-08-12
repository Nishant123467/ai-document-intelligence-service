
from app.services.chunking_service import ChunkingService


text = """
Patient Clinical Report

Patient has Type 2 diabetes.

The patient also has hypertension.

Blood pressure is 150/95.

Blood glucose level is elevated.

The patient should continue regular monitoring.
"""


chunker = ChunkingService(
    chunk_size=100,
    chunk_overlap=20
)

chunks = chunker.split_text(text)

print("Number of chunks:", len(chunks))

for index, chunk in enumerate(chunks, start=1):

    print("\n--------------------")
    print(f"Chunk {index}")
    print("--------------------")
    print(chunk)

