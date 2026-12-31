
import sqlite3

conn = sqlite3.connect("data/transcripts.db")

question = "deploy an app to Google Cloud"

words = question.split()
query = " OR ".join('"' + word + '"' for word in words)

results = conn.execute("""
    SELECT video_id, start_sec, text, bm25(captions)
    FROM captions
    WHERE captions MATCH ?
    ORDER BY bm25(captions)
    LIMIT 10
""", (query,)).fetchall()

for video_id, timestamp, text, score in results:

    print("\nVideo:", video_id)
    print("Timestamp:", timestamp)
    print("YouTube URL:")
    print(
        f"https://www.youtube.com/watch?v={video_id}&t={int(timestamp)}s"
    )
    print("Transcript:", text[:300])
    print("Score:", score)

conn.close()
