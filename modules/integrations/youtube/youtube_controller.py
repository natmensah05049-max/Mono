"""
MONO YouTube Integration
Search videos, control playback, manage playlists, download content.
"""

import os
import re
import json
import subprocess
from pathlib import Path
from typing import Optional, List, Dict
from urllib.parse import quote_plus


class YouTubeController:
    """
    YouTube controller for MONO.

    Features:
    - Search videos and channels
    - Control playback (via browser or API)
    - Get video info, transcripts
    - Download audio/video
    - Manage playlists
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent.parent / "config" / "youtube_config.json"

        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.api_key = self.config.get('api_key')

        # Default download directory
        self.download_dir = Path.home() / "Videos" / "MONO_Downloads"
        self.download_dir.mkdir(parents=True, exist_ok=True)

    def _load_config(self) -> Dict:
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {}

    def _save_config(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    def setup_api(self, api_key: str) -> str:
        """Configure YouTube Data API"""
        self.config['api_key'] = api_key
        self.api_key = api_key
        self._save_config()
        return "YouTube API configured. Get key at: https://console.cloud.google.com/apis/credentials"

    # ─── Search ──────────────────────────────────────────────────

    def search(self, query: str, max_results: int = 5) -> str:
        """Search YouTube videos"""
        if self.api_key:
            return self._search_api(query, max_results)
        return self._search_scrape(query, max_results)

    def _search_api(self, query: str, max_results: int = 5) -> str:
        """Search using YouTube Data API"""
        try:
            import requests

            url = "https://www.googleapis.com/youtube/v3/search"
            params = {
                'part': 'snippet',
                'q': query,
                'maxResults': max_results,
                'type': 'video',
                'key': self.api_key
            }

            response = requests.get(url, params=params, timeout=10)
            data = response.json()

            if 'error' in data:
                return f"API Error: {data['error']['message']}"

            items = data.get('items', [])
            if not items:
                return f"No results found for '{query}'"

            output = [f"🔍 YouTube Search: '{query}'\n"]

            for i, item in enumerate(items, 1):
                title = item['snippet']['title']
                channel = item['snippet']['channelTitle']
                video_id = item['id']['videoId']
                published = item['snippet']['publishedAt'][:10]

                output.append(f"  {i}. {title}")
                output.append(f"     👤 {channel} | 📅 {published}")
                output.append(f"     🔗 https://youtube.com/watch?v={video_id}\n")

            return "\n".join(output)

        except Exception as e:
            return f"Search error: {e}"

    def _search_scrape(self, query: str, max_results: int = 5) -> str:
        """Search without API (using yt-dlp)"""
        try:
            result = subprocess.run(
                ['yt-dlp', '--print', '%(title)s|%(channel)s|%(id)s|%(duration_string)s',
                 f"ytsearch{max_results}:{query}"],
                capture_output=True, text=True, timeout=30
            )

            if result.returncode != 0:
                return f"Search failed. Install yt-dlp: pip install yt-dlp"

            lines = result.stdout.strip().split('\n')
            output = [f"🔍 YouTube Search: '{query}'\n"]

            for i, line in enumerate(lines, 1):
                if '|' in line:
                    parts = line.split('|')
                    if len(parts) >= 3:
                        output.append(f"  {i}. {parts[0]}")
                        output.append(f"     👤 {parts[1]} | ⏱️ {parts[3] if len(parts) > 3 else 'N/A'}")
                        output.append(f"     🔗 https://youtube.com/watch?v={parts[2]}\n")

            return "\n".join(output)

        except FileNotFoundError:
            return "yt-dlp not found. Install: pip install yt-dlp"
        except Exception as e:
            return f"Search error: {e}"

    # ─── Video Info ──────────────────────────────────────────────

    def get_video_info(self, url: str) -> str:
        """Get detailed video information"""
        try:
            result = subprocess.run(
                ['yt-dlp', '--dump-json', url],
                capture_output=True, text=True, timeout=30
            )

            if result.returncode != 0:
                return f"Failed to get info: {result.stderr}"

            data = json.loads(result.stdout)

            info = [
                f"📺 {data.get('title', 'Unknown')}",
                f"👤 Channel: {data.get('uploader', 'Unknown')}",
                f"👁️  Views: {data.get('view_count', 'N/A'):,}",
                f"👍 Likes: {data.get('like_count', 'N/A'):,}",
                f"⏱️  Duration: {data.get('duration_string', 'N/A')}",
                f"📅 Uploaded: {data.get('upload_date', 'N/A')}",
                f"📝 {data.get('description', 'No description')[:200]}..."
            ]

            return "\n".join(info)

        except Exception as e:
            return f"Info error: {e}"

    # ─── Playback Control ──────────────────────────────────────

    def play(self, query: str) -> str:
        """Play a video in default browser"""
        try:
            # First search for the video
            result = subprocess.run(
                ['yt-dlp', '--print', '%(id)s', f"ytsearch1:{query}"],
                capture_output=True, text=True, timeout=30
            )

            if result.returncode != 0:
                return f"Could not find video: {query}"

            video_id = result.stdout.strip()
            url = f"https://youtube.com/watch?v={video_id}"

            # Open in browser
            import webbrowser
            webbrowser.open(url)

            return f"▶️  Playing: https://youtube.com/watch?v={video_id}"

        except Exception as e:
            return f"Play error: {e}"

    def play_url(self, url: str) -> str:
        """Play a specific URL"""
        try:
            import webbrowser
            webbrowser.open(url)
            return f"▶️  Opening: {url}"
        except Exception as e:
            return f"Open error: {e}"

    # ─── Download ──────────────────────────────────────────────

    def download_audio(self, url: str, filename: Optional[str] = None) -> str:
        """Download audio from YouTube"""
        try:
            output_template = str(self.download_dir / "%(title)s.%(ext)s")

            cmd = [
                'yt-dlp',
                '-x',  # Extract audio
                '--audio-format', 'mp3',
                '--audio-quality', '0',  # Best quality
                '-o', output_template,
                url
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            if result.returncode == 0:
                return f"🎵 Audio downloaded to {self.download_dir}"
            return f"Download failed: {result.stderr[:200]}"

        except FileNotFoundError:
            return "yt-dlp not found. Install: pip install yt-dlp"
        except Exception as e:
            return f"Download error: {e}"

    def download_video(self, url: str, quality: str = "best") -> str:
        """Download video from YouTube"""
        try:
            output_template = str(self.download_dir / "%(title)s.%(ext)s")

            cmd = [
                'yt-dlp',
                '-f', quality,
                '-o', output_template,
                url
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            if result.returncode == 0:
                return f"🎬 Video downloaded to {self.download_dir}"
            return f"Download failed: {result.stderr[:200]}"

        except FileNotFoundError:
            return "yt-dlp not found. Install: pip install yt-dlp"
        except Exception as e:
            return f"Download error: {e}"

    # ─── Transcript ────────────────────────────────────────────

    def get_transcript(self, url: str) -> str:
        """Get video transcript"""
        try:
            from youtube_transcript_api import YouTubeTranscriptApi

            # Extract video ID
            video_id = self._extract_video_id(url)
            if not video_id:
                return "Could not extract video ID from URL."

            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)

            # Format transcript
            full_text = "\n".join([f"[{item['start']:.1f}s] {item['text']}" for item in transcript_list])

            # Save to file
            transcript_file = self.download_dir / f"transcript_{video_id}.txt"
            with open(transcript_file, 'w', encoding='utf-8') as f:
                f.write(full_text)

            return f"📝 Transcript saved: {transcript_file}\n\n{full_text[:1000]}..."

        except ImportError:
            return "Install youtube-transcript-api: pip install youtube-transcript-api"
        except Exception as e:
            return f"Transcript error: {e}"

    def _extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from URL"""
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\/)([0-9A-Za-z_-]{11})',
            r'(?:youtu\.be\/)([0-9A-Za-z_-]{11})'
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        return None

    # ─── Playlist ──────────────────────────────────────────────

    def playlist_info(self, url: str) -> str:
        """Get playlist information"""
        try:
            result = subprocess.run(
                ['yt-dlp', '--flat-playlist', '--print', '%(title)s|%(id)s', url],
                capture_output=True, text=True, timeout=60
            )

            if result.returncode != 0:
                return f"Failed: {result.stderr[:200]}"

            lines = result.stdout.strip().split('\n')
            output = [f"📋 Playlist ({len(lines)} videos):\n"]

            for i, line in enumerate(lines[:20], 1):
                if '|' in line:
                    parts = line.split('|')
                    output.append(f"  {i}. {parts[0]}")

            if len(lines) > 20:
                output.append(f"  ... and {len(lines) - 20} more")

            return "\n".join(output)

        except Exception as e:
            return f"Playlist error: {e}"

    def download_playlist(self, url: str, audio_only: bool = False) -> str:
        """Download entire playlist"""
        try:
            output_template = str(self.download_dir / "%(playlist_title)s" / "%(title)s.%(ext)s")

            cmd = ['yt-dlp', '-o', output_template]

            if audio_only:
                cmd.extend(['-x', '--audio-format', 'mp3'])

            cmd.append(url)

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)

            if result.returncode == 0:
                return f"📥 Playlist downloaded to {self.download_dir}"
            return f"Download failed: {result.stderr[:200]}"

        except Exception as e:
            return f"Download error: {e}"

    # ─── Trending ──────────────────────────────────────────────

    def trending(self, region: str = "US", max_results: int = 10) -> str:
        """Get trending videos"""
        if self.api_key:
            try:
                import requests

                url = "https://www.googleapis.com/youtube/v3/videos"
                params = {
                    'part': 'snippet,statistics',
                    'chart': 'mostPopular',
                    'regionCode': region,
                    'maxResults': max_results,
                    'key': self.api_key
                }

                response = requests.get(url, params=params, timeout=10)
                data = response.json()

                items = data.get('items', [])
                output = [f"🔥 Trending in {region}:\n"]

                for i, item in enumerate(items, 1):
                    title = item['snippet']['title']
                    channel = item['snippet']['channelTitle']
                    views = int(item['statistics'].get('viewCount', 0))
                    video_id = item['id']

                    output.append(f"  {i}. {title}")
                    output.append(f"     👤 {channel} | 👁️ {views:,} views")
                    output.append(f"     🔗 https://youtube.com/watch?v={video_id}\n")

                return "\n".join(output)

            except Exception as e:
                return f"Trending error: {e}"

        return "YouTube API key required for trending. Use 'setup youtube api <key>'"
