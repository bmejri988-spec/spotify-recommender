Spotify AI Music Recommender

A personalized music recommendation system that suggests songs based on your Spotify liked tracks.
Built with Streamlit and the Spotify Web API, with a simple AI content-based scoring for recommendations.

------------------------------------------------------------
Features:

- Login securely via Spotify OAuth.
- Fetch your liked songs with metadata (genres, popularity, release date).
- Build a user taste profile (top genres, preferred popularity, release years).
- Generate a candidate pool from:
    - Liked artists (other tracks)
    - Related artists
    - New releases in preferred genres
- AI-based scoring and ranking of candidate tracks.
- Display top recommended songs with Spotify links in Streamlit.

------------------------------------------------------------
Prerequisites:

- Python >= 3.9
- Spotify Developer Account

------------------------------------------------------------
Spotify API Setup:

1. Go to Spotify Developer Dashboard: https://developer.spotify.com/dashboard/
2. Click "Create an App"
3. Fill in App Name and Description
4. Set Redirect URI to:
    http://localhost:5000/callback
5. Copy your Client ID and Client Secret

------------------------------------------------------------
Setting .env:

Create a .env file in the project root:

SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://localhost:5000/callback

> Make sure the redirect URI matches the one set in your Spotify app.

------------------------------------------------------------
How to Run:

1. Clone the repository:
    git clone https://github.com/bmejri988-spec/spotify-recommender.git
    cd spotify-recommender

2. Install dependencies:
    pip install -r requirements.txt

3. Run the Streamlit app:
    streamlit run app.py

4. A browser window will open:
    - Click "Login with Spotify"
    - Allow permissions
    - Your liked songs and recommendations will appear.

------------------------------------------------------------
How It Works:

1. Spotify OAuth Login → securely fetch your user data.
2. Liked Songs Fetch → metadata collected: artist, album, popularity, genres, release date.
3. User Taste Profile → top genres, average popularity, top release years.
4. Candidate Generation → songs from liked artists, related artists, new releases.
5. AI Scoring & Ranking → weighted scoring based on genre match, popularity, and release year.
6. Display Recommendations → top tracks with Spotify links.

------------------------------------------------------------
Notes:

- Token Expiration: Access tokens expire in ~1 hour. Re-login may be required.
- Rate Limits: Spotify API has rate limits; fetching many tracks may take time.
- Data Privacy: This app uses your personal Spotify data for recommendations only, not stored externally.

------------------------------------------------------------
Project Structure:

spotify-recommender/
│
├── app.py                # Main Streamlit app
├── .env                  # Spotify API keys
├── requirements.txt      # Python dependencies
└── README.md

------------------------------------------------------------
References:

- Spotify Web API: https://developer.spotify.com/documentation/web-api/
- Spotipy Python Library: https://spotipy.readthedocs.io/
- Streamlit Documentation: https://docs.streamlit.io/
