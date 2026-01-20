import streamlit as st
import os, json, time
from dotenv import load_dotenv
from spotipy import Spotify
from spotipy.oauth2 import SpotifyOAuth
from threading import Thread
from flask import Flask, request, redirect
import pandas as pd
from collections import Counter

# ----------------------
# Load environment variables
# ----------------------
load_dotenv()

REDIRECT_URI = os.getenv("SPOTIPY_REDIRECT_URI")
CLIENT_ID = os.getenv("SPOTIPY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIPY_CLIENT_SECRET")
SCOPE = "user-library-read user-read-private"

# ----------------------
# Flask callback server
# ----------------------
app = Flask(__name__)
sp_oauth = SpotifyOAuth(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    redirect_uri=REDIRECT_URI,
    scope=SCOPE,
    cache_path=".spotify_cache"
)

@app.route("/callback")
def callback():
    code = request.args.get("code")
    token_info = sp_oauth.get_access_token(code, as_dict=True)
    with open("access_token.json", "w") as f:
        json.dump(token_info, f)
    return redirect(REDIRECT_URI)

def run_flask():
    app.run(port=5000)

Thread(target=run_flask, daemon=True).start()

# ----------------------
# Streamlit UI
# ----------------------
st.set_page_config(page_title="Spotify Recommender", layout="wide")
st.title("🎧 Spotify Recommendation System")

# ----------------------
# Spotify login
# ----------------------
access_token = None
if os.path.exists("access_token.json"):
    with open("access_token.json") as f:
        token_info = json.load(f)
    access_token = token_info.get("access_token")

if not access_token:
    auth_url = sp_oauth.get_authorize_url()
    st.markdown(f"[Login with Spotify]({auth_url})", unsafe_allow_html=True)
    st.info("Waiting for Spotify login...")

    for i in range(60):
        if os.path.exists("access_token.json"):
            with open("access_token.json") as f:
                token_info = json.load(f)
            access_token = token_info.get("access_token")
            break
        time.sleep(1)

if not access_token:
    st.error("Could not log in to Spotify. Please try again.")
    st.stop()

st.success("✅ Spotify login successful!")

# Increase timeout to avoid ReadTimeout errors
sp = Spotify(auth=access_token, requests_timeout=30)
try:
    user = sp.current_user()
    st.write(f"Logged in as: **{user['display_name']}**")
except Exception as e:
    st.error(f"Failed to fetch user profile: {e}")
    st.stop()

# ----------------------
# Fetch liked songs + metadata
# ----------------------
st.subheader("🎵 Your Liked Songs with Metadata")

liked_songs = []
liked_ids = []
track_metadata = []

try:
    results = sp.current_user_saved_tracks(limit=50)
except Exception as e:
    st.error(f"Failed to fetch liked tracks: {e}")
    st.stop()

while results:
    for item in results['items']:
        track = item['track']
        track_id = track['id']
        track_name = track['name']
        artist_name = track['artists'][0]['name']
        artist_id = track['artists'][0]['id']
        album = track['album']['name']
        release_date = track['album']['release_date']
        popularity = track['popularity']

        # Fetch genres safely with try/except
        try:
            artist_info = sp.artist(artist_id)
            genres = artist_info.get('genres', [])
        except:
            genres = []

        liked_songs.append(f"{track_name} - {artist_name}")
        liked_ids.append(track_id)
        track_metadata.append({
            "id": track_id,
            "name": track_name,
            "artist": artist_name,
            "album": album,
            "release_date": release_date,
            "popularity": popularity,
            "genres": genres
        })

    if results['next']:
        try:
            results = sp.next(results)
        except:
            results = None
    else:
        results = None

if not liked_ids:
    st.warning("No liked songs found in your library.")
    st.stop()

st.text_area("Your liked songs", "\n".join(liked_songs), height=300)

st.subheader("Sample Metadata")
for track in track_metadata[:5]:
    st.write(track)

# ----------------------
# User Taste Profile
# ----------------------
st.subheader("🧠 User Taste Profile")

df_tracks = pd.DataFrame(track_metadata)

# 1️⃣ Genre distribution
all_genres = []
for g_list in df_tracks['genres']:
    all_genres.extend(g_list)

genre_counts = Counter(all_genres)
top_genres = genre_counts.most_common(5)

st.markdown("**Top Genres:**")
for genre, count in top_genres:
    st.write(f"- {genre} ({count} tracks)")

# 2️⃣ Popularity preference
avg_popularity = df_tracks['popularity'].mean()
st.markdown(f"**Average Track Popularity:** {avg_popularity:.2f} / 100")

# 3️⃣ Release year preference
release_years = df_tracks['release_date'].apply(lambda x: int(x[:4]))
year_counts = Counter(release_years)
top_years = year_counts.most_common(3)

st.markdown("**Most Liked Release Years:**")
for year, count in top_years:
    st.write(f"- {year} ({count} tracks)")

st.subheader("Full User Taste Profile (DataFrame)")
st.dataframe(df_tracks)

# ----------------------
# Candidate Songs Generation (optional, can be slow)
# ----------------------
st.subheader("🎯 Candidate Songs Generation")
candidate_tracks = []
candidate_ids = set(liked_ids)  # avoid duplicates

# Fetch tracks from liked artists (top 5 artists only to avoid timeout)
unique_artists = list(set(df_tracks['artist']))
for artist_name in unique_artists[:5]:
    try:
        search_result = sp.search(q=f"artist:{artist_name}", type="artist")
        if search_result['artists']['items']:
            artist_id = search_result['artists']['items'][0]['id']
            top_tracks = sp.artist_top_tracks(artist_id, country='US')['tracks']
            for t in top_tracks:
                if t['id'] not in candidate_ids:
                    candidate_tracks.append({
                        "id": t['id'],
                        "name": t['name'],
                        "artist": t['artists'][0]['name'],
                        "popularity": t['popularity'],
                        "release_date": t['album']['release_date'],
                        "url": t['external_urls']['spotify']
                    })
                    candidate_ids.add(t['id'])
    except:
        continue

st.success(f"Generated {len(candidate_tracks)} candidate songs for recommendation!")

# Display first 10 candidates
st.subheader("Sample Candidate Songs")
for t in candidate_tracks[:10]:
    st.markdown(f"- {t['name']} - {t['artist']} ([Listen on Spotify]({t['url']}))")


st.subheader("🤖 AI Scoring & Ranking of Candidates")

# Prepare for scoring
top_genre_names = [genre for genre, _ in top_genres]
top_year_list = [year for year, _ in top_years]

for track in candidate_tracks:
    # 1️⃣ Genre score
    track_genres = []
    try:
        artist_info = sp.search(q=f"artist:{track['artist']}", type="artist")['artists']['items'][0]
        track_genres = artist_info.get('genres', [])
    except:
        track_genres = []

    genre_score = 0
    if track_genres:
        matches = sum([genre in top_genre_names for genre in track_genres])
        genre_score = matches / max(len(top_genre_names), 1)  # normalize 0-1

    # 2️⃣ Popularity score
    pop_score = 1 - abs(track['popularity'] - avg_popularity) / 100

    # 3️⃣ Release year score
    track_year = int(track['release_date'][:4])
    year_diff = min([abs(track_year - y) for y in top_year_list])
    year_score = 1 - (year_diff / 50)  # normalize roughly for 50-year range

    # 4️⃣ Final score (weights can be adjusted)
    final_score = 0.5 * genre_score + 0.3 * pop_score + 0.2 * year_score
    track['score'] = round(final_score, 3)

# Rank candidates
ranked_tracks = sorted(candidate_tracks, key=lambda x: x['score'], reverse=True)

st.success(f"Top {min(20, len(ranked_tracks))} Recommendations Ready!")

# Display top recommendations
st.subheader("🎶 Top Recommended Songs")
for t in ranked_tracks[:20]:
    st.markdown(f"- {t['name']} - {t['artist']} (Score: {t['score']}) [Listen on Spotify]({t['url']})")
