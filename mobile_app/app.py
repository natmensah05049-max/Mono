"""
MONO Mobile App Companion
Flask-based web interface for remote control via phone/tablet.
"""

from flask import Flask, render_template, request, jsonify, session
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Add parent to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

app = Flask(__name__, 
    template_folder='templates',
    static_folder='static'
)
app.secret_key = 'mono-mobile-app-secret-key-2026'


class MobileInterface:
    """Mobile web interface for MONO"""

    def __init__(self):
        self.mono = None
        self.connected = False

    def connect_mono(self):
        """Connect to MONO instance"""
        try:
            from mono import MonoAssistant
            self.mono = MonoAssistant()
            self.connected = True
            return True
        except Exception as e:
            print(f"MONO connection error: {e}")
            return False


mono_interface = MobileInterface()


# ─── Routes ──────────────────────────────────────────────────

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('index.html')


@app.route('/api/status')
def api_status():
    """Get MONO status"""
    if not mono_interface.connected:
        mono_interface.connect_mono()

    try:
        import psutil
        return jsonify({
            'status': 'online',
            'cpu': psutil.cpu_percent(),
            'ram': psutil.virtual_memory().percent,
            'connected': mono_interface.connected,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


@app.route('/api/command', methods=['POST'])
def api_command():
    """Execute a command"""
    data = request.json
    command = data.get('command', '')

    if not mono_interface.connected:
        return jsonify({'error': 'MONO not connected'})

    try:
        response = mono_interface.mono.process(command)
        return jsonify({
            'command': command,
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/voice', methods=['POST'])
def api_voice():
    """Execute voice command"""
    # In real implementation, would receive audio blob
    data = request.json
    text = data.get('text', '')

    return api_command() if text else jsonify({'error': 'No voice input'})


@app.route('/api/memory')
def api_memory():
    """Get memory stats"""
    if not mono_interface.connected:
        return jsonify({'error': 'MONO not connected'})

    try:
        stats = mono_interface.mono.memory.get_memory_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/files', methods=['GET', 'POST'])
def api_files():
    """File operations"""
    if request.method == 'GET':
        query = request.args.get('search', '')
        if mono_interface.connected:
            result = mono_interface.mono.files.search(query)
            return jsonify({'result': result})
        return jsonify({'error': 'Not connected'})

    elif request.method == 'POST':
        data = request.json
        action = data.get('action')
        if action == 'read':
            result = mono_interface.mono.files.read(data.get('path'))
            return jsonify({'content': result})
        return jsonify({'error': 'Unknown action'})


@app.route('/api/spotify', methods=['POST'])
def api_spotify():
    """Spotify control"""
    if not mono_interface.connected:
        return jsonify({'error': 'Not connected'})

    data = request.json
    action = data.get('action')

    if action == 'play':
        result = mono_interface.mono.spotify.play(data.get('query'))
    elif action == 'pause':
        result = mono_interface.mono.spotify.pause()
    elif action == 'next':
        result = mono_interface.mono.spotify.next_track()
    elif action == 'now_playing':
        result = mono_interface.mono.spotify.now_playing()
    else:
        result = 'Unknown action'

    return jsonify({'result': result})


@app.route('/api/home', methods=['POST'])
def api_home():
    """Home automation control"""
    if not mono_interface.connected:
        return jsonify({'error': 'Not connected'})

    data = request.json
    device = data.get('device')
    action = data.get('action')

    result = mono_interface.mono.home.control_light(device, action)
    return jsonify({'result': result})


@app.route('/api/screenshot')
def api_screenshot():
    """Take screenshot"""
    if not mono_interface.connected:
        return jsonify({'error': 'Not connected'})

    result = mono_interface.mono.screen.screenshot()
    return jsonify({'result': result})


@app.route('/api/weather')
def api_weather():
    """Get weather"""
    location = request.args.get('location', '')
    from modules.weather_module import WeatherModule
    weather = WeatherModule()
    result = weather.get_weather(location)
    return jsonify({'weather': result})


@app.route('/api/system')
def api_system():
    """System info"""
    try:
        import psutil
        return jsonify({
            'cpu_percent': psutil.cpu_percent(),
            'ram': {
                'total': psutil.virtual_memory().total // (1024**3),
                'used': psutil.virtual_memory().used // (1024**3),
                'percent': psutil.virtual_memory().percent
            },
            'disk': {
                'total': psutil.disk_usage('/').total // (1024**3),
                'used': psutil.disk_usage('/').used // (1024**3),
                'percent': psutil.disk_usage('/').percent
            },
            'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)})


# ─── Main ────────────────────────────────────────────────────

def run_mobile_app(host='0.0.0.0', port=5000, debug=False):
    """Start the mobile companion app"""
    print(f"\n📱 MONO Mobile App starting...")
    print(f"   URL: http://{host}:{port}")
    print(f"   Access from your phone on the same network!")
    print(f"   Press Ctrl+C to stop\n")

    mono_interface.connect_mono()
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    run_mobile_app()
