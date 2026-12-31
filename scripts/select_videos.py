
import json

INPUT = "data/all_video_metadata.jsonl"
OUTPUT = "data/selected_videos.jsonl"

ALLOWED_CHANNELS = {
    "Tools in Data Science",
    "IIT Madras - B.S. Degree Programme"
}

ANAND_S_EXCLUDE = {
    "49LjxNvxyVs",
    "coOYoHVrWU0"
}

selected = {}

with open(INPUT, "r", encoding="utf-8") as file:
    for line in file:
        try:
            item = json.loads(line)
            channel = item.get("channel", "")
            video_id = item.get("id", "")

            if channel in ALLOWED_CHANNELS:
                selected[video_id] = item

            elif channel == "Anand S" and video_id not in ANAND_S_EXCLUDE:
                selected[video_id] = item

        except json.JSONDecodeError:
            continue

with open(OUTPUT, "w", encoding="utf-8") as file:
    for item in selected.values():
        file.write(json.dumps(item, ensure_ascii=False) + "\n")

print("Selected candidate videos:", len(selected))
print("Saved to:", OUTPUT)
