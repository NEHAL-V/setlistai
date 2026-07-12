from fastapi import FastAPI
import pandas as pd
import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

df = pd.read_csv("archive/dataset.csv")
df = df.drop_duplicates(subset=["track_name", "artists"])

mood_map = {
    "sad": {"valence": (0.0, 0.3), "energy": (0.0, 0.4)},
    "happy": {"valence": (0.7, 1.0), "energy": (0.5, 1.0)},
    "energetic": {"valence": (0.4, 1.0), "energy": (0.7, 1.0)},
    "calm": {"valence": (0.3, 0.7), "energy": (0.0, 0.3)},
    "focused": {"valence": (0.2, 0.6), "energy": (0.2, 0.5)},
}

def filter_by_mood(df, min_valence, max_valence, min_energy, max_energy):
    result = df[
        (df["valence"] >= min_valence) &
        (df["valence"] <= max_valence) &
        (df["energy"] >= min_energy) &
        (df["energy"] <= max_energy)
    ]
    return result

def get_playlist(mood, df, genre=None):
    ranges = mood_map[mood]
    v_min, v_max = ranges["valence"]
    e_min, e_max = ranges["energy"]
    result = filter_by_mood(df, v_min, v_max, e_min, e_max)
    if genre is not None:
        if genre in df["track_genre"].unique():
            result = result[result["track_genre"] == genre]
    return result


def explain_song(song, mood, genre):
    valence = song["valence"]
    energy = song["energy"]

    if valence < 0.3:
        mood_desc = "melancholic"
    elif valence < 0.6:
        mood_desc = "mellow"
    else:
        mood_desc = "upbeat"

    if energy < 0.3:
        energy_desc = "low-energy"
    elif energy < 0.6:
        energy_desc = "mid-energy"
    else:
        energy_desc = "high-energy"

    reason = f"{energy_desc}, {mood_desc} track that matches a {mood} mood"
    if genre:
        reason += f" ({genre} genre)"

    return reason

def parse_intent(user_text):
    prompt = f"""
You are a music mood classifier. Given a user's text, output ONLY a JSON object with two fields:
- "mood": pick exactly one from ["sad", "happy", "energetic", "calm", "focused"]
- "genre": pick one real music genre that fits (e.g. "pop", "acoustic", "ambient", "lo-fi", "rock"), or null if unclear

User text: "{user_text}"

Respond with ONLY the JSON object, no other text.
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    text = response.choices[0].message.content.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    result = json.loads(text)
    return result

@app.get("/playlist")
def playlist(mood: str, genre: str = None):
    result = get_playlist(mood, df, genre)
    songs = result[["track_name", "artists", "track_genre", "valence", "energy"]].head(10)
    return songs.to_dict(orient="records")

@app.get("/smart_playlist")
def smart_playlist(prompt: str):
    try:
        intent = parse_intent(prompt)
        mood = intent["mood"]
        genre = intent.get("genre")
        result = get_playlist(mood, df, genre)
        songs = result[["track_name", "artists", "track_genre", "valence", "energy"]].head(10)
        songs_list = songs.to_dict(orient="records")

        for song in songs_list:
            song["reason"] = explain_song(song, mood, genre)

        return {
            "detected_mood": mood,
            "detected_genre": genre,
            "songs": songs_list
        }
    except Exception as e:
        return {"error": str(e)}