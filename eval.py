import requests

test_prompts = [
    "songs for a rainy 2am coding session",
    "upbeat music for a workout",
    "sad songs after a breakup",
    "calm music for studying",
    "high energy party songs",
]

for prompt in test_prompts:
    response = requests.get(
        "http://127.0.0.1:8000/smart_playlist",
        params={"prompt": prompt}
    )
    data = response.json()

    num_songs = len(data.get("songs", []))
    mood = data.get("detected_mood")
    genre = data.get("detected_genre")

    print(f"Prompt: {prompt}")
    print(f"  Detected mood: {mood}, genre: {genre}")
    print(f"  Songs returned: {num_songs}")
    print()