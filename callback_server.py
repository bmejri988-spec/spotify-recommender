from flask import Flask, request, redirect
import os, json
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# Load Spotify credentials from env
SCOPE = "user-library-read user-read-private"
sp_oauth = SpotifyOAuth(
    client_id=os.getenv("SPOTIPY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
    scope=SCOPE,
    cache_path=".spotify_cache"
)

# Endpoint to catch the redirect from Spotify
@app.route("/callback")
def callback():
    code = request.args.get("code")
    token_info = sp_oauth.get_access_token(code)
    
    # Save token for Streamlit to read
    with open("access_token.json", "w") as f:
        json.dump(token_info, f)
    
    # Redirect user back to Streamlit
    streamlit_url = "http://localhost:8501"  # or your ngrok URL
    return redirect(streamlit_url)
