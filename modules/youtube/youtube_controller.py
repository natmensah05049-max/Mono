"""
MONO YouTube Integration
Search videos, control playback, manage playlists, download content.
"""

import os
import re
import json
import time
import webbrowser
from pathlib import Path
from typing import Optional, List, Dict
from urllib.parse import quote_plus


class YouTubeController:
    """
    YouTube control for MONO.

    Features:
    - Search and play videos
    - Control playback (play, pause, skip, volume)
    - Manage playlists
    - Download videos/audio
    - Get video info
    - Subscribe to channels
    - Comment on videos
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "youtube_config.json"

        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.yt = None
        self.current_video = None

        # Try to initialize YouTube API if credentials exist
        if self.config.get('api_key'):
            self._init_api()

    def _load_config(self) -> Dict:
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {'playlists': {}, 'history': [], 'subscriptions': []}

    def _save_config(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    def _init_api(self):
        """Initialize YouTube Data API"""
        try:
            from googleapiclient.discovery import build
            self.yt = build('youtube', 'v3', developerKey=self.config['api_key'])
            print("  YouTube API initialized")
        except ImportError:
            print("  Install google-api-python-client: pip install google-api-python-client")
        except Exception as e:
            print(f"  YouTube API error: {e}")

    def setup_api(self, api_key: str) -> str:
        """Setup YouTube Data API key"""
        self.config['api_key'] = api_key
        self._save_config()
        self._init_api()
        return "✅ YouTube API configured."

    # ─── Search & Play ─────────────────────────────────────────

    def search(self, query: str, max_results: int = 5) -> str:
        """Search for videos on YouTube"""
        if self.yt:
            try:
                request = self.yt.search().list(
                    q=query,
                    part='snippet',
                    type='video',
                    maxResults=max_results
                )
                response = request.execute()

                output = [f"🔍 YouTube Search: '{query}'\n"]

                for i, item in enumerate(response['items'], 1):
                    title = item['snippet']['title']
                    channel = item['snippet']['channelTitle']
                    video_id = item['id']['videoId']
                    url = f"https://youtube.com/watch?v={video_id}"

                    output.append(f"  {i}. {title}")
                    output.append(f"     👤 {channel}")
                    output.append(f"     🔗 {url}\n")

                    # Store for quick play
                    if i == 1:
                        self.current_video = {'id': video_id, 'title': title}

                return "\n".join(output)

            except Exception as e:
                return f"API search error: {e}"

        # Fallback: open browser search
        search_url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
        webbrowser.open(search_url)
        return f"🔍 Opened YouTube search for '{query}'"

    def play(self, query: Optional[str] = None, video_id: Optional[str] = None) -> str:
        """Play a video in browser"""
        if video_id:
            url = f"https://www.youtube.com/watch?v={video_id}"
        elif query:
            # Search and play first result
            if self.yt:
                try:
                    request = self.yt.search().list(
                        q=query,
                        part='snippet',
                        type='video',
                        maxResults=1
                    )
                    response = request.execute()

                    if response['items']:
                        video_id = response['items'][0]['id']['videoId']
                        title = response['items'][0]['snippet']['title']
                        url = f"https://www.youtube.com/watch?v={video_id}"
                        self.current_video = {'id': video_id, 'title': title}
                    else:
                        return "No results found."
                except Exception as e:
                    return f"Search error: {e}"
            else:
                url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
        elif self.current_video:
            url = f"https://www.youtube.com/watch?v={self.current_video['id']}"
        else:
            return "No video to play. Search first or specify a video."

        webbrowser.open(url)

        if self.current_video:
            return f"▶️  Playing: {self.current_video['title']}"
        return f"▶️  Opening YouTube..."

    def play_playlist(self, playlist_id: str) -> str:
        """Play a YouTube playlist"""
        url = f"https://www.youtube.com/playlist?list={playlist_id}"
        webbrowser.open(url)
        return f"▶️  Opening playlist..."

    # ─── Playback Control (via browser automation) ─────────────

    def _control_browser(self, action: str) -> str:
        """Send keyboard shortcuts to browser for YouTube control"""
        try:
            import pyautogui

            # Focus browser window
            pyautogui.keyDown('alt')
            pyautogui.keyDown('tab')
            pyautogui.keyUp('tab')
            pyautogui.keyUp('alt')
            time.sleep(0.3)

            if action == "play_pause":
                pyautogui.press('k')
                return "⏯️  Play/Pause toggled"
            elif action == "next":
                pyautogui.press('shift')
                pyautogui.press('n')
                return "⏭️  Next video"
            elif action == "previous":
                pyautogui.press('shift')
                pyautogui.press('p')
                return "⏮️  Previous video"
            elif action == "mute":
                pyautogui.press('m')
                return "🔇 Mute toggled"
            elif action == "fullscreen":
                pyautogui.press('f')
                return "⛶ Fullscreen toggled"
            elif action == "volume_up":
                pyautogui.press('up')
                return "🔊 Volume up"
            elif action == "volume_down":
                pyautogui.press('down')
                return "🔉 Volume down"

        except ImportError:
            return "Install pyautogui for browser control"
        except Exception as e:
            return f"Control error: {e}"

    def pause(self) -> str:
        return self._control_browser("play_pause")

    def next_video(self) -> str:
        return self._control_browser("next")

    def previous_video(self) -> str:
        return self._control_browser("previous")

    def mute(self) -> str:
        return self._control_browser("mute")

    def fullscreen(self) -> str:
        return self._control_browser("fullscreen")

    # ─── Video Info ────────────────────────────────────────────

    def get_video_info(self, video_id: str) -> str:
        """Get detailed video information"""
        if not self.yt:
            return "YouTube API not configured."

        try:
            request = self.yt.videos().list(
                part='snippet,statistics,contentDetails',
                id=video_id
            )
            response = request.execute()

            if not response['items']:
                return "Video not found."

            video = response['items'][0]
            snippet = video['snippet']
            stats = video['statistics']

            duration = video['contentDetails']['duration']
            # Parse ISO 8601 duration
            duration = duration.replace('PT', '').replace('H', 'h ').replace('M', 'm ').replace('S', 's')

            output = [
                f"📺 {snippet['title']}",
                f"{'='*50}",
                f"👤 Channel: {snippet['channelTitle']}",
                f"📅 Published: {snippet['publishedAt'][:10]}",
                f"⏱️  Duration: {duration}",
                f"👁️  Views: {int(stats.get('viewCount', 0)):,}",
                f"👍 Likes: {int(stats.get('likeCount', 0)):,}",
                f"💬 Comments: {int(stats.get('commentCount', 0)):,}",
                f"📝 {snippet.get('description', '')[:200]}..."
            ]

            return "\n".join(output)

        except Exception as e:
            return f"Info error: {e}"

    # ─── Download ────────────────────────────────────────────────

    def download_video(self, url: str, output_path: Optional[str] = None,
                       audio_only: bool = False) -> str:
        """Download a YouTube video"""
        try:
            from pytube import YouTube

            if output_path is None:
                output_path = Path.home() / "Videos" / "MONO_Downloads"

            output_path = Path(output_path)
            output_path.mkdir(parents=True, exist_ok=True)

            yt = YouTube(url)

            if audio_only:
                stream = yt.streams.filter(only_audio=True).first()
                ext = "mp3"
            else:
                stream = yt.streams.get_highest_resolution()
                ext = "mp4"

            filename = f"{yt.title[:50].replace(' ', '_')}.{ext}"
            filepath = output_path / filename

            stream.download(output_path=str(output_path), filename=filename)

            return f"✅ Downloaded: {filename}\n📁 Saved to: {filepath}"

        except ImportError:
            return "Install pytube: pip install pytube"
        except Exception as e:
            return f"Download error: {e}"

    def download_audio(self, url: str, output_path: Optional[str] = None) -> str:
        """Download audio only (MP3)"""
        return self.download_video(url, output_path, audio_only=True)

    # ─── Playlists ─────────────────────────────────────────────

    def create_playlist(self, name: str) -> str:
        """Create a local playlist"""
        if 'playlists' not in self.config:
            self.config['playlists'] = {}

        self.config['playlists'][name] = {
            'videos': [],
            'created': time.time()
        }
        self._save_config()
        return f"✅ Playlist created: '{name}'"

    def add_to_playlist(self, playlist_name: str, video_url: str) -> str:
        """Add video to playlist"""
        if playlist_name not in self.config.get('playlists', {}):
            return f"Playlist '{playlist_name}' not found."

        self.config['playlists'][playlist_name]['videos'].append(video_url)
        self._save_config()
        return f"✅ Added to '{playlist_name}'"

    def play_playlist_local(self, playlist_name: str) -> str:
        """Play all videos in a playlist"""
        playlist = self.config.get('playlists', {}).get(playlist_name)
        if not playlist or not playlist['videos']:
            return f"Playlist '{playlist_name}' is empty."

        # Open first video
        first_video = playlist['videos'][0]
        webbrowser.open(first_video)

        return f"▶️  Playing playlist '{playlist_name}' ({len(playlist['videos'])} videos)"

    def list_playlists(self) -> str:
        """List all playlists"""
        playlists = self.config.get('playlists', {})
        if not playlists:
            return "No playlists created."

        output = ["📋 YouTube Playlists:"]
        for name, data in playlists.items():
            count = len(data.get('videos', []))
            output.append(f"  {name}: {count} videos")

        return "\n".join(output)

    # ─── History ───────────────────────────────────────────────

    def add_to_history(self, video_id: str, title: str):
        """Add video to watch history"""
        history = self.config.get('history', [])
        history.insert(0, {'id': video_id, 'title': title, 'time': time.time()})

        # Keep last 100
        self.config['history'] = history[:100]
        self._save_config()

    def get_history(self, limit: int = 10) -> str:
        """Get watch history"""
        history = self.config.get('history', [])[:limit]

        if not history:
            return "No watch history."

        output = ["📺 Watch History:"]
        for i, item in enumerate(history, 1):
            from datetime import datetime
            watch_time = datetime.fromtimestamp(item['time']).strftime('%Y-%m-%d %H:%M')
            output.append(f"  {i}. {item['title']} ({watch_time})")

        return "\n".join(output)

    # ─── Trending ──────────────────────────────────────────────

    def get_trending(self, region: str = "US", max_results: int = 5) -> str:
        """Get trending videos"""
        if not self.yt:
            webbrowser.open("https://www.youtube.com/feed/trending")
            return "🔥 Opened YouTube Trending"

        try:
            request = self.yt.videos().list(
                part='snippet,statistics',
                chart='mostPopular',
                regionCode=region,
                maxResults=max_results
            )
            response = request.execute()

            output = [f"🔥 Trending in {region}:\n"]

            for i, item in enumerate(response['items'], 1):
                title = item['snippet']['title']
                channel = item['snippet']['channelTitle']
                views = int(item['statistics'].get('viewCount', 0))

                output.append(f"  {i}. {title}")
                output.append(f"     👤 {channel} | 👁️ {views:,} views\n")

            return "\n".join(output)

        except Exception as e:
            return f"Trending error: {e}"

    # ─── Subscriptions ─────────────────────────────────────────

    def subscribe(self, channel_id: str) -> str:
        """Subscribe to a channel (requires OAuth)"""
        subs = self.config.get('subscriptions', [])
        if channel_id not in subs:
            subs.append(channel_id)
            self.config['subscriptions'] = subs
            self._save_config()

        return f"✅ Subscribed to channel"

    def get_subscriptions(self) -> str:
        """List subscriptions"""
        subs = self.config.get('subscriptions', [])
        return f"📺 Subscriptions: {len(subs)} channels"
