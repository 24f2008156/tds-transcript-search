
import os
import re
import sqlite3

from fastapi import FastAPI
from pydantic import BaseModel

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "transcripts.db")

app = FastAPI(title="TDS Transcript Search API")


class SearchRequest(BaseModel):
    question: str



def search_database(question):
    stopwords = {
        "where", "what", "when", "how", "why",
        "do", "does", "did", "they", "the",
        "a", "an", "in", "on", "to", "for",
        "is", "are", "of", "and", "show",
        "me", "can", "i", "we", "it",
        "use", "using", "explain", "explained"
    }

    words = re.findall(r"[a-z0-9]+", question.lower())

    keywords = []
    for word in words:
        if word not in stopwords and word not in keywords:
            keywords.append(word)

    if not keywords:
        return []

    query = " OR ".join('"' + word + '"' for word in keywords)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        results = conn.execute("""
            SELECT video_id, start_sec, text,
                   bm25(captions) AS score
            FROM captions
            WHERE captions MATCH ?
            ORDER BY score
            LIMIT 200
        """, (query,)).fetchall()
    finally:
        conn.close()

    ranked = []

    for result in results:
        transcript = result["text"].lower()

        coverage = 0
        for word in keywords:
            if word in transcript:
                coverage += 1

        ranked.append({
            "video_id": result["video_id"],
            "timestamp": int(float(result["start_sec"])),
            "url": (
                f"https://www.youtube.com/watch?v="
                f"{result['video_id']}&t="
                f"{int(float(result['start_sec']))}s"
            ),
            "transcript": result["text"][:500],
            "score": result["score"],
            "coverage": coverage
        })

    ranked.sort(
        key=lambda item: (
            -item["coverage"],
            item["score"]
        )
    )

    matches = []
    seen_videos = set()

    for result in ranked:
        video_id = result["video_id"]

        if video_id in seen_videos:
            continue

        seen_videos.add(video_id)

        result.pop("coverage")
        matches.append(result)

        if len(matches) == 5:
            break

    return matches


@app.get("/")
def home():
    return {
        "message": "TDS Transcript Search API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database_exists": os.path.exists(DB_PATH)
    }


@app.post("/search")
def search(request: SearchRequest):

    if not os.path.exists(DB_PATH):
        return {
            "error": "Transcript database not found"
        }

    results = search_database(request.question)

    return {
        "question": request.question,
        "count": len(results),
        "results": results
    }
