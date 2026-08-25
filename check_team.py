from database.connection import get_db_connection
conn = get_db_connection()
cur = conn.cursor()
cur.execute("SELECT content FROM document_embeddings WHERE content ILIKE '%team%' LIMIT 10;")
for row in cur.fetchall():
    print(row[0][:500])
    print('---')
