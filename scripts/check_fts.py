import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "transcripts.db")

conn = sqlite3.connect(DB_PATH)

queries = [
    '"google" AND "cloud"',
    '"deploy" AND "app"',
    '"docker" OR "flask"',
    '"deploy" OR "google" OR "cloud"'
]

for query in queries:
    results = conn.execute(
        """
        SELECT video_id, start_sec, text
        FROM captions
        WHERE captions MATCH ?
        ORDER BY bm25(captions)
        LIMIT 5
        """,
        (query,)
    ).fetchall()

    print("\nQUERY:", query)
    print("Results:", len(results))

    for row in results:
        print(row[0], row[1], row[2][:150])

conn.close()