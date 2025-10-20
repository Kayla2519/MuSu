import os, random

from flask import Flask, request, redirect, session, url_for

from spotipy import Spotify
from spotipy.oauth2 import SpotifyOAuth
from spotipy.cache_handler import FlaskSessionCacheHandler

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(64)

# Spotify app credentials
client_id = "1aaf8e65994a48f78edc3b37c950deea"
client_secret = "0e19bc6af9c542dfa724961b643d854b"
redirect_uri = "http://127.0.0.1:5000/callback"
scope = 'playlist-read-private playlist-modify-public playlist-modify-private'

cache_handler = FlaskSessionCacheHandler(session)
sp_oauth = SpotifyOAuth(
    client_id=client_id,
    client_secret=client_secret,
    redirect_uri=redirect_uri,
    scope=scope,
    cache_handler=cache_handler,
    show_dialog=True
)
sp = Spotify(auth_manager=sp_oauth)

@app.route('/')
def home():
    if not sp_oauth.validate_token(cache_handler.get_cached_token()):
        auth_url = sp_oauth.get_authorize_url()
        return redirect(auth_url)
    return redirect(url_for('get_playlists'))

@app.route('/callback')
def callback():
    sp_oauth.get_access_token(request.args['code'])
    return redirect(url_for('select_moods'))

@app.route('/select_moods', methods=['GET', 'POST'])
def select_moods():
    moods = ["Happy", "Sad", "Chill", "Energetic", "Angry"]

    if request.method == "POST":
        selected_moods = request.form.getlist('moods')
        session['moods'] = selected_moods
        return redirect(url_for('select_genres'))
    
    # Placeholder Example
    return '''
        <h1>Select Your Mood(s)</h1>
        <form method="post">
            {}
            <br><br>
            <input type="submit" value="Next">
        </form>
        <form action="/logout" method="get" style="margin-top:10px;">
            <input type="submit" value="Logout">
        </form>
    '''.format(''.join([f'<input type="checkbox" name="moods" value="{m}">{m}<br>' for m in moods]))

mood_to_genres = {
    "Happy": ["Pop", "Dance"],
    "Sad": ["Acoustic", "Indie", "Blues"],
    "Chill": ["Lo-Fi", "Jazz", "Ambient"],
    "Energetic": ["Rock", "Hip-Hop", "EDM"],
    "Angry": ["Metal", "Hard Rock", "Punk"],
}

@app.route('/select_genres', methods=['GET', 'POST'])
def select_genres():
    selected_moods = session.get('moods', [])
    if not selected_moods:
        return "No moods selected! Please go back and select one or more moods."

    genres = []
    for mood in selected_moods:
        genres.extend(mood_to_genres.get(mood, []))
    genres = list(set(genres))

    if request.method == "POST":
        selected_genres = request.form.getlist('genres')
        session['genres'] = selected_genres
        return redirect(url_for('get_songs'))
    
    # Placeholder Example
    return '''
        <h1>Select Your Genre(s)</h1>
        <form method="post">
            {}
            <br><br>
            <input type="submit" value="Get Songs">
        </form>
        <form action="/select_moods" method="get" style="margin-top:10px; display:inline;">
            <input type="submit" value="Back">
        </form>
        <form action="/logout" method="get" style="margin-top:10px; display:inline; margin-left:10px;">
            <input type="submit" value="Logout">
        </form>
    '''.format(''.join([f'<input type="checkbox" name="genres" value="{g}">{g}<br>' for g in genres]))

@app.route('/get_songs')
def get_songs():
    selected_genres = session.get('genres', [])
    if not selected_genres:
        return "No genres selected! Please go back and select one or more genres."

    genre = random.choice(selected_genres)

    results = sp.search(q=f"{genre}", type="artist", limit=10)
    artists = results['artists']['items']
    if not artists:
        return "No artists found for this genre."

    artist = random.choice(artists)

    top_tracks = sp.artist_top_tracks(artist['id'])['tracks']
    if not top_tracks:
        return "No top tracks found for this artist."

    track = random.choice(top_tracks)

    song_info = {
        "name": track['name'],
        "artist": artist['name'],
        "album_cover": track['album']['images'][0]['url'] if track['album']['images'] else "",
        "spotify_url": track['external_urls']['spotify']
    }

    # Placeholder Example
    html = f'''
        <h1>Your Song Suggestion</h1>
        <div>
            <img src="{song_info['album_cover']}" width="200"><br>
            <strong>{song_info['name']}</strong> by {song_info['artist']}<br>
            <a href="{song_info['spotify_url']}" target="_blank">Listen on Spotify</a><br><br>

            <form action="/get_songs" method="get" style="display:inline;">
                <input type="submit" value="Get Another Song">
            </form>

            <form action="/select_genres" method="get" style="display:inline; margin-left:10px;">
                <input type="submit" value="Back">
            </form>

            <form action="/select_moods" method="get" style="display:inline; margin-left:10px;">
                <input type="submit" value="Start Over">
            </form>

            <form action="/logout" method="get" style="display:inline; margin-left:10px;">
                <input type="submit" value="Logout">
            </form>
        </div>
    '''

    return html

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
