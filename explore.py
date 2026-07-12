import pandas as pd

df = pd.read_csv("archive/dataset.csv")

print(df.shape)
print(df.columns)
print(df.head())
print(list(df.columns))

df = df.drop(columns=["Unnamed: 0"])

print(df["valence"].describe())
print(df["track_genre"].unique())

def filter_by_mood(df, min_valence, max_valence, min_energy, max_energy):
    result = df[
        (df["valence"] >= min_valence) &
        (df["valence"] <= max_valence) &
        (df["energy"] >= min_energy) &
        (df["energy"] <= max_energy)
    ]
    return result

sad_songs = filter_by_mood(df, min_valence=0.0, max_valence=0.3, min_energy=0.0, max_energy=0.4)
print(sad_songs[["track_name", "artists", "valence", "energy"]].head(10))

df = df.drop_duplicates(subset=["track_name", "artists"])
print(df.shape)

mood_map = {
    "sad": {"valence": (0.0, 0.3), "energy": (0.0, 0.4)},
    "happy": {"valence": (0.7, 1.0), "energy": (0.5, 1.0)},
    "energetic": {"valence": (0.4, 1.0), "energy": (0.7, 1.0)},
    "calm": {"valence": (0.3, 0.7), "energy": (0.0, 0.3)},
    "focused": {"valence": (0.2, 0.6), "energy": (0.2, 0.5)},
}

def get_playlist(mood, df):
    ranges = mood_map[mood]
    v_min, v_max = ranges["valence"]
    e_min, e_max = ranges["energy"]
    return filter_by_mood(df, v_min, v_max, e_min, e_max)

playlist = get_playlist("energetic", df)
print(playlist[["track_name", "artists", "valence", "energy"]].head(10))

def get_playlist(mood, df, genre=None):
    ranges = mood_map[mood]
    v_min, v_max = ranges["valence"]
    e_min, e_max = ranges["energy"]
    result = filter_by_mood(df, v_min, v_max, e_min, e_max)

    if genre is not None:
        result = result[result["track_genre"] == genre]

    return result

playlist = get_playlist("energetic", df, genre="pop")
print(playlist[["track_name", "artists", "track_genre", "valence", "energy"]].head(10))