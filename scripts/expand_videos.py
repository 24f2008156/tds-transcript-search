
import re
import html
from urllib.parse import urlparse, parse_qs

import yt_dlp

INPUT = "data/video_urls.txt"
OUTPUT = "data/video_ids.txt"

video_ids = set()
playlist_ids = set()

def extract_ids(raw_url):
    url = html.unescape(raw_url.strip())

    if not url:
        return

    try:
        parsed = urlparse(url)
        host = parsed.netloc.lower()
        path = parsed.path

        if "youtube.com" not in host and "youtu.be" not in host:
            return

        if host.endswith("youtu.be"):
            video_id = path.strip("/").split("/")[0]

            if re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
                video_ids.add(video_id)

        elif path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]

            if re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
                video_ids.add(video_id)

        elif path.startswith("/shorts/") or path.startswith("/embed/"):
            video_id = path.split("/")[2]

            if re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
                video_ids.add(video_id)

        playlist_id = parse_qs(parsed.query).get("list", [""])[0]

        if re.fullmatch(r"[A-Za-z0-9_-]+", playlist_id):
            playlist_ids.add(playlist_id)

    except Exception:
        pass


with open(INPUT, "r", encoding="utf-8") as file:
    for line in file:
        extract_ids(line)


print("Direct video IDs:", len(video_ids))
print("Playlists found:", len(playlist_ids))

options = {
    "quiet": True,
    "no_warnings": True,
    "extract_flat": "in_playlist",
    "ignoreerrors": True,
    "skip_download": True,
    "socket_timeout": 20,
}

with yt_dlp.YoutubeDL(options) as ydl:
    for number, playlist_id in enumerate(sorted(playlist_ids), 1):
        url = "https://www.youtube.com/playlist?list=" + playlist_id

        print(
            "Expanding playlist",
            number,
            "of",
            len(playlist_ids)
        )

        try:
            info = ydl.extract_info(url, download=False)

            if not info:
                continue

            entries = info.get("entries", [])

            for entry in entries:
                if not entry:
                    continue

                video_id = entry.get("id")

                if video_id and re.fullmatch(
                    r"[A-Za-z0-9_-]{11}", video_id
                ):
                    video_ids.add(video_id)

        except Exception as error:
            print("Could not expand playlist:", playlist_id)
            print(str(error)[:150])


with open(OUTPUT, "w", encoding="utf-8") as file:
    for video_id in sorted(video_ids):
        file.write(video_id + "\n")


print("\nExpansion completed.")
print("Unique video IDs:", len(video_ids))
print("Saved to:", OUTPUT)
