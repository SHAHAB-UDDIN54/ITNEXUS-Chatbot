from scraper.scraper import scrape_page
from ingestion.chunker import chunk_text
from ingestion.embedding import create_embedding
from database.vector_store import store_embedding

PAGES = [
    "https://itnexus.org/",
    "https://itnexus.org/about",
    "https://itnexus.org/services",
    "https://itnexus.org/team",
    "https://itnexus.org/projects",
    "https://itnexus.org/blog",
    "https://itnexus.org/contact",
    "https://itnexus.org/careers",
    "https://itnexus.org/case-studies",
    "https://itnexus.org/portfolio",
]

total_chunks = 0

for url in PAGES:
    print(f"\n{'='*50}")
    print(f"Scraping: {url}")
    print('='*50)
    result = scrape_page(url)
    if result.get("error"):
        print(f"FAILED: {result['error']}")
        continue
    text = result.get("text", "").strip()
    if not text:
        print("WARNING: No text found.")
        continue
    print(f"Characters scraped: {len(text)}")
    print(f"Title: {result.get('title','')}")
    chunks = chunk_text(text, chunk_size=800, overlap=120)
    print(f"Chunks created: {len(chunks)}")
    for i, chunk in enumerate(chunks):
        embedding = create_embedding(chunk)
        store_embedding(
            content=chunk,
            embedding=embedding,
            metadata={
                "source_url": url,
                "title": result.get("title", ""),
                "chunk_number": i+1,
                "total_chunks": len(chunks)
            }
        )
        print(f"  Stored chunk {i+1}/{len(chunks)}")
    total_chunks += len(chunks)
    print(f"DONE: {url}")

print(f"\n{'='*50}")
print(f"ALL PAGES COMPLETED!")
print(f"Total chunks stored: {total_chunks}")
print('='*50)
