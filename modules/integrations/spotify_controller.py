"""
MONO Spotify Integration
Control music playback, search songs, manage playlists.
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict


class SpotifyController:
    """Spotify control for MONO"""

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "spotify_config.json"

        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.sp = None

        if self.config.get('client_id'):
            self._connect()

    def _load_config(self) -> Dict:
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {}

    def _save_config(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    def setup(self, client_id: str, client_secret: str, redirect_uri: str = "http://localhost:8888/callback") -> str:
        """Setup Spotify API credentials"""
        self.config = {
            'client_id': client_id,
            'client_secret': client_secret,
            'redirect_uri': redirect_uri
        }
        self._save_config()
        return self._connect()

    def _connect(self) -> str:
        """Connect to Spotify API"""
        try:
            import spotipy
            from spotipy.oauth2 import SpotifyOAuth

            self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
                client_id=self.config['client_id'],
                client_secret=self.config['client_secret'],
                redirect_uri=self.config['redirect_uri'],
                scope="user-read-playback-state,user-modify-playback-state,user-read-currently-playing,playlist-read-private"
            ))

            user = self.sp.current_user()
            return f"🎵 Connected to Spotify as {user['display_name']}"

        except ImportError:
            return "Install spotipy: pip install spotipy"
        except Exception as e:
            return f"Spotify connection failed: {e}"

    def play(self, query: Optional[str] = None) -> str:
        """Start or resume playback"""
        if not self.sp:
            return "Spotify not configured."

        try:
            if query:
                results = self.sp.search(q=query, type='track', limit=1)
                if results['tracks']['items']:
                    track = results['tracks']['items'][0]
                    self.sp.start_playback(uris=[track['uri']])
                    return f"🎵 Now playing: {track['name']} by {track['artists'][0]['name']}"
                return "Song not found."
            else:
                self.sp.start_playback()
                return "▶️  Playback resumed"

        except Exception as e:
            return f"Play error: {e}"

    def pause(self) -> str:
        """Pause playback"""
        if not self.sp:
            return "Spotify not configured."

        try:
            self.sp.pause_playback()
            return "⏸️  Playback paused"
        except Exception as e:
            return f"Pause error: {e}"

    def next_track(self) -> str:
        """Skip to next track"""
        if not self.sp:
            return "Spotify not configured."

        try:
            self.sp.next_track()
            return "⏭️  Next track"
        except Exception as e:
            return f"Skip error: {e}"

    def previous_track(self) -> str:
        """Go to previous track"""
        if not self.sp:
            return "Spotify not configured."

        try:
            self.sp.previous_track()
            return "⏮️  Previous track"
        except Exception as e:
            return f"Previous error: {e}"

    def now_playing(self) -> str:
        """Show currently playing track"""
        if not self.sp:
            return "Spotify not configured."

        try:
            current = self.sp.current_playback()
            if current and current['is_playing']:
                track = current['item']
                artists = ", ".join([a['name'] for a in track['artists']])
                progress = current['progress_ms'] // 1000
                duration = track['duration_ms'] // 1000

                progress_str = f"{progress//60}:{progress%60:02d}"
                duration_str = f"{duration//60}:{duration%60:02d}"

                return f"🎵 Now Playing:\n  {track['name']}\n  by {artists}\n  [{progress_str}/{duration_str}]"

            return "No music currently playing."

        except Exception as e:
            return f"Now playing error: {e}"

    def search(self, query: str, type_: str = "track") -> str:
        """Search for music"""
        if not self.sp:
            return "Spotify not configured."

        try:
            results = self.sp.search(q=query, type=type_, limit=5)

            items = results[f'{type_}s']['items']
            if not items:
                return f"No {type_}s found for '{query}'"

            output = [f"🔍 Spotify Search: '{query}'\n"]
            for i, item in enumerate(items, 1):
                if type_ == 'track':
                    artists = ", ".join([a['name'] for a in item['artists']])
                    output.append(f"  {i}. {item['name']} - {artists}")
                elif type_ == 'artist':
                    output.append(f"  {i}. {item['name']} ({item.get('followers', {}).get('total', 0)} followers)")
                elif type_ == 'playlist':
                    output.append(f"  {i}. {item['name']} by {item['owner']['display_name']}")

            return "\n".join(output)

        except Exception as e:
            return f"Search error: {e}"

    def volume(self, level: int) -> str:
        """Set volume (0-100)"""
        if not self.sp:
            return "Spotify not configured."

        try:
            level = max(0, min(100, level))
            self.sp.volume(level)
            return f"🔊 Volume set to {level}%"
        except Exception as e:
            return f"Volume error: {e}"
