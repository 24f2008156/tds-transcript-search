import app

question = "Where do they show how to deploy an app to Google Cloud?"

print("App file:", app.__file__)
print("Database:", app.DB_PATH)

results = app.search_database(question)

print("Number of results:", len(results))

for result in results:
    print("\nVideo ID:", result["video_id"])
    print("Timestamp:", result["timestamp"])
    print("URL:", result["url"])
    print("Transcript:", result["transcript"][:150])