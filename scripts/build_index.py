import os
import json
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CAPTION_DIR = os.path.join(BASE_DIR, "data", "captions")
DB_PATH = os.path.join(BASE_DIR, "data", "transcripts.db")

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS captions")

cur.execute("""
CREATE VIRTUAL TABLE captions USING fts5(
    video_id UNINDEXED,
    start_sec UNINDEXED,
    text
)
""")

count = 0

for filename in os.listdir(CAPTION_DIR):

    if not filename.endswith(".json3"):
        continue

    video_id = filename.replace(".json3", "")
    if video_id.endswith(".en"):
        video_id = video_id[:-3]
    filepath = os.path.join(CAPTION_DIR, filename)

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        buckets = {}

        for event in data.get("events", []):

            if "tStartMs" not in event:
                continue

            start = event["tStartMs"] / 1000
            bucket = int(start // 30) * 30

            text = ""

            for segment in event.get("segs", []):
                text += segment.get("utf8", "")

            text = text.strip()

            if not text:
                continue

            if bucket not in buckets:
                buckets[bucket] = []

            buckets[bucket].append(text)

        for start, texts in buckets.items():

            combined = " ".join(texts)

            cur.execute(
                "INSERT INTO captions VALUES (?, ?, ?)",
                (video_id, start, combined)
            )

            count += 1

    except Exception as e:
        print("Skipped:", filename, str(e))

    if count % 100 == 0:
        print("Indexed chunks:", count)

conn.commit()
conn.close()

print("\nINDEX BUILD COMPLETE")
print("Total transcript chunks:", count)
print("Database:", DB_PATH)
