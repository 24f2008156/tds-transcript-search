
import re
import time
from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from bs4 import BeautifulSoup

BASE = "https://tds.s-anand.net"
OUTPUT = "data/video_urls.txt"

# Start from the official course home and known archive pages.
SEEDS = [
    BASE + "/",
    BASE + "/2026-09/",
    BASE + "/2026-09/live-sessions/",
    BASE + "/2026-05/",
    BASE + "/2026-05/live-sessions/",
    BASE + "/2026-01/archive/",
    BASE + "/2025-09/",
    BASE + "/live-sessions/",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; TDS-Transcript-Collector/1.0)"
}

YOUTUBE_PATTERN = re.compile(
    r"https?://(?:www\.)?(?:youtube\.com|youtu\.be|"
    r"youtube-nocookie\.com)/[^\s\"'<>]+",
    re.IGNORECASE
)

session = requests.Session()
session.headers.update(HEADERS)

visited = set()
youtube_links = set()
queue = deque((url, 0) for url in SEEDS)

MAX_PAGES = 3000
MAX_DEPTH = 8


def clean_url(url):
    url = urldefrag(url)[0]
    return url.rstrip("/")


def is_official_tds(url):
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and (
        parsed.netloc == "tds.s-anand.net"
    )


def save_youtube_links(text):
    for match in YOUTUBE_PATTERN.findall(text):
        link = match.rstrip(".,);]")
        youtube_links.add(link)


print("Starting official TDS website crawl...")

while queue and len(visited) < MAX_PAGES:
    current, depth = queue.popleft()
    current = clean_url(current)

    if current in visited:
        continue

    if not is_official_tds(current):
        continue

    visited.add(current)

    try:
        response = session.get(current, timeout=20)

        if response.status_code != 200:
            continue

        content_type = response.headers.get("Content-Type", "")

        if "html" not in content_type.lower():
            continue

        html = response.text
        soup = BeautifulSoup(html, "html.parser")

        # Find YouTube links in page source and embedded video attributes.
        save_youtube_links(html)

        for tag in soup.find_all(["a", "iframe", "source"]):
            for attribute in ["href", "src", "data-src"]:
                value = tag.get(attribute)

                if not value:
                    continue

                absolute = urljoin(current, value)

                if "youtube.com" in absolute or "youtu.be" in absolute:
                    youtube_links.add(absolute)
                elif (
                    depth < MAX_DEPTH
                    and is_official_tds(absolute)
                ):
                    queue.append((absolute, depth + 1))

        if len(visited) % 50 == 0:
            print(
                "Pages:", len(visited),
                "| YouTube links:", len(youtube_links),
                "| Remaining:", len(queue)
            )

        time.sleep(0.05)

    except requests.RequestException as error:
        print("Skipped:", current, error)


with open(OUTPUT, "w", encoding="utf-8") as file:
    for link in sorted(youtube_links):
        file.write(link + "\n")

print("\nDiscovery completed.")
print("Pages visited:", len(visited))
print("YouTube links found:", len(youtube_links))
print("Saved to:", OUTPUT)
