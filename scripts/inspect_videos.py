
import csv
import yt_dlp

INPUT = "data/video_ids.txt"
OUTPUT = "data/video_sample.csv"

with open(INPUT, "r", encoding="utf-8") as file:
    video_ids = [line.strip() for line in file if line.strip()]

# Inspect the first 30 videos initially.
sample = video_ids[:30]

options = {
    "quiet": True,
    "no_warnings": True,
    "skip_download": True,
    "ignoreerrors": True,
    "socket_timeout": 20
}

rows = []

with yt_dlp.YoutubeDL(options) as ydl:
    for number, video_id in enumerate(sample, 1):
        url = "https://www.youtube.com/watch?v=" + video_id

        print("Checking", number, "of", len(sample), video_id)

        try:
            info = ydl.extract_info(url, download=False)

            if not info:
                continue

            rows.append({
                "id": video_id,
                "title": info.get("title", ""),
                "channel": info.get("channel", ""),
                "uploader": info.get("uploader", ""),
                "duration": info.get("duration", 0),
                "url": url
            })

        except Exception as error:
            print("Skipped:", video_id, str(error)[:100])

with open(OUTPUT, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "id", "title", "channel",
            "uploader", "duration", "url"
        ]
    )
    writer.writeheader()
    writer.writerows(rows)

print("\nInspection complete.")
print("Videos inspected:", len(rows))
print("Saved:", OUTPUT)
