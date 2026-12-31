
import json
import os
import yt_dlp

INPUT = "data/video_ids.txt"
OUTPUT = "data/all_video_metadata.jsonl"

with open(INPUT, "r", encoding="utf-8") as file:
    video_ids = [x.strip() for x in file if x.strip()]

# Resume: don't inspect IDs already saved.
done = set()

if os.path.exists(OUTPUT):
    with open(OUTPUT, "r", encoding="utf-8") as file:
        for line in file:
            try:
                item = json.loads(line)
                done.add(item["id"])
            except Exception:
                pass

remaining = [x for x in video_ids if x not in done]

print("Total videos:", len(video_ids))
print("Already inspected:", len(done))
print("Remaining:", len(remaining))

options = {
    "quiet": True,
    "no_warnings": True,
    "skip_download": True,
    "ignoreerrors": True,
    "socket_timeout": 20,
    "extractor_retries": 2
}

with yt_dlp.YoutubeDL(options) as ydl:
    with open(OUTPUT, "a", encoding="utf-8") as file:
        for number, video_id in enumerate(remaining, 1):
            url = "https://www.youtube.com/watch?v=" + video_id

            print(
                "[" + str(number) + "/" + str(len(remaining)) + "]",
                video_id
            )

            try:
                info = ydl.extract_info(url, download=False)

                if not info:
                    continue

                item = {
                    "id": video_id,
                    "title": info.get("title", ""),
                    "channel": info.get("channel", ""),
                    "channel_id": info.get("channel_id", ""),
                    "uploader": info.get("uploader", ""),
                    "duration": info.get("duration", 0),
                    "upload_date": info.get("upload_date", "")
                }

                file.write(json.dumps(item, ensure_ascii=False) + "\n")
                file.flush()

            except Exception as error:
                print("Skipped:", str(error)[:120])

print("\nMetadata collection finished.")
print("Saved to:", OUTPUT)
