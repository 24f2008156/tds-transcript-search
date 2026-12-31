
import json
import os
import yt_dlp

INPUT = "data/selected_videos.jsonl"
OUTPUT_DIR = "data/captions"

os.makedirs(OUTPUT_DIR, exist_ok=True)

with open(INPUT, "r", encoding="utf-8") as file:
    videos = [json.loads(line) for line in file if line.strip()]

options = {
    "skip_download": True,
    "writesubtitles": True,
    "writeautomaticsub": True,
    "subtitleslangs": ["en", "en-US", "en-GB"],
    "subtitlesformat": "json3",
    "outtmpl": os.path.join(OUTPUT_DIR, "%(id)s.%(ext)s"),
    "ignoreerrors": True,
    "quiet": False,
    "no_warnings": True,
    "socket_timeout": 25,
    "retries": 2,
    "extractor_retries": 2
}

success = 0
failed = 0

with yt_dlp.YoutubeDL(options) as ydl:
    for number, video in enumerate(videos, 1):
        video_id = video["id"]
        url = "https://www.youtube.com/watch?v=" + video_id

        print(
            "\n[" + str(number) + "/" + str(len(videos)) + "]",
            video.get("title", video_id)
        )

        try:
            info = ydl.extract_info(url, download=False)

            if not info:
                failed += 1
                continue

            subtitles = info.get("subtitles", {})
            automatic = info.get("automatic_captions", {})

            has_english = any(
                language in subtitles or language in automatic
                for language in ["en", "en-US", "en-GB"]
            )

            if has_english:
                ydl.download([url])
                success += 1
            else:
                print("No English captions available.")
                failed += 1

        except Exception as error:
            print("Failed:", str(error)[:150])
            failed += 1

print("\nCAPTION COLLECTION FINISHED")
print("Videos with English captions:", success)
print("Videos without captions or failed:", failed)
print("Caption directory:", OUTPUT_DIR)
