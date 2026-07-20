"""MONO Home Automation"""

import requests
import json
from typing import Optional, Dict, List
from pathlib import Path


class HomeAutomation:
    """Smart Home Controller for MONO."""

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "home_config.json"
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.hue_bridge = None
        self.tuya_api = None
        self.mqtt_client = None
        self.ha_ws = None
        self._init_connections()

    def _load_config(self) -> Dict:
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {}

    def _save_config(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    def _init_connections(self):
        if 'hue' in self.config:
            self._init_hue()
        if 'tuya' in self.config:
            self._init_tuya()
        if 'mqtt' in self.config:
            self._init_mqtt()
        if 'home_assistant' in self.config:
            self._init_home_assistant()

    def _init_hue(self):
        try:
            from phue import Bridge
            ip = self.config['hue'].get('ip')
            username = self.config['hue'].get('username')
            if ip and username:
                self.hue_bridge = Bridge(ip, username)
                print(f"  Hue Bridge connected at {ip}")
        except ImportError:
            print("  Install phue: pip install phue")
        except Exception as e:
            print(f"  Hue connection failed: {e}")

    def hue_setup(self, bridge_ip: str) -> str:
        try:
            from phue import Bridge
            bridge = Bridge(bridge_ip)
            bridge.connect()
            self.config['hue'] = {
                'ip': bridge_ip,
                'username': bridge.username
            }
            self._save_config()
            self.hue_bridge = bridge
            return f"Hue Bridge connected! Found {len(bridge.lights)} lights."
        except Exception as e:
            return f"Hue setup failed: {e}"

    def list_lights(self) -> str:
        if not self.hue_bridge:
            return "Hue not configured. Run 'setup hue <ip>' first."
        lights = []
        for light in self.hue_bridge.lights:
            status = "ON" if light.on else "OFF"
            lights.append(f"  💡 {light.name}: {status} (brightness: {light.brightness}/254)")
        return "Hue Lights:\n" + "\n".join(lights)

    def control_light(self, light_name: str, action: str, **kwargs) -> str:
        if not self.hue_bridge:
            return "Hue not configured."
        try:
            light = self.hue_bridge.get_light_objects('name').get(light_name)
            if not light:
                return f"Light '{light_name}' not found."
            if action == "on":
                light.on = True
                return f"💡 {light_name} turned ON"
            elif action == "off":
                light.on = False
                return f"💡 {light_name} turned OFF"
            elif action == "brightness":
                level = kwargs.get('level', 128)
                light.on = True
                light.brightness = min(254, max(0, level))
                return f"💡 {light_name} brightness set to {level}"
            elif action == "color":
                color = kwargs.get('color', 'white')
                color_map = {
                    'white': [0.31, 0.32], 'red': [0.67, 0.32],
                    'green': [0.17, 0.71], 'blue': [0.14, 0.08],
                    'yellow': [0.43, 0.50], 'orange': [0.55, 0.40],
                    'purple': [0.27, 0.10], 'pink': [0.41, 0.20]
                }
                xy = color_map.get(color.lower(), color_map['white'])
                light.on = True
                light.xy = xy
                return f"💡 {light_name} color set to {color}"
            return f"Unknown action: {action}"
        except Exception as e:
            return f"Light control error: {e}"

    def _init_tuya(self):
        try:
            from tuya_connector import TuyaOpenAPI
            config = self.config['tuya']
            self.tuya_api = TuyaOpenAPI(
                config['endpoint'], config['access_id'], config['access_key']
            )
            self.tuya_api.connect(config.get('username'), config.get('password'))
            print("  Tuya API connected")
        except ImportError:
            print("  Install tuya-connector-python")
        except Exception as e:
            print(f"  Tuya connection failed: {e}")

    def tuya_setup(self, access_id: str, access_key: str, endpoint: str = "https://openapi.tuyaus.com") -> str:
        self.config['tuya'] = {
            'access_id': access_id, 'access_key': access_key, 'endpoint': endpoint
        }
        self._save_config()
        self._init_tuya()
        return "Tuya configured."

    def list_tuya_devices(self) -> str:
        if not self.tuya_api:
            return "Tuya not configured."
        try:
            user_id = self.config['tuya'].get('user_id', '')
            response = self.tuya_api.get(f"/v1.0/users/{user_id}/devices")
            devices = response.get('result', [])
            output = ["Tuya Devices:"]
            for d in devices:
                status = 'ON' if d.get('status', [{}])[0].get('value') else 'OFF'
                output.append(f"  🔌 {d.get('name')} ({d.get('category')}) - {status}")
            return "\n".join(output)
        except Exception as e:
            return f"Tuya error: {e}"

    def _init_mqtt(self):
        try:
            import paho.mqtt.client as mqtt
            config = self.config['mqtt']
            self.mqtt_client = mqtt.Client()
            if config.get('username'):
                self.mqtt_client.username_pw_set(config['username'], config.get('password'))
            self.mqtt_client.connect(config['broker'], config.get('port', 1883))
            self.mqtt_client.loop_start()
            print(f"  MQTT connected to {config['broker']}")
        except ImportError:
            print("  Install paho-mqtt: pip install paho-mqtt")
        except Exception as e:
            print(f"  MQTT connection failed: {e}")

    def mqtt_publish(self, topic: str, message: str) -> str:
        if not self.mqtt_client:
            return "MQTT not configured."
        try:
            self.mqtt_client.publish(topic, message)
            return f"Published to {topic}: {message}"
        except Exception as e:
            return f"MQTT publish error: {e}"

    def _init_home_assistant(self):
        try:
            config = self.config['home_assistant']
            self.ha_url = config.get('url')
            self.ha_token = config.get('token')
            print(f"  Home Assistant configured: {self.ha_url}")
        except ImportError:
            print("  Install websocket-client: pip install websocket-client")

    def ha_call_service(self, domain: str, service: str, entity_id: str, service_data: Optional[Dict] = None) -> str:
        if not self.ha_url or not self.ha_token:
            return "Home Assistant not configured."
        try:
            url = f"{self.ha_url}/api/services/{domain}/{service}"
            headers = {"Authorization": f"Bearer {self.ha_token}", "Content-Type": "application/json"}
            data = {"entity_id": entity_id}
            if service_data:
                data.update(service_data)
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code == 200:
                return f"Service called: {domain}.{service} on {entity_id}"
            return f"HA error: {response.status_code}"
        except Exception as e:
            return f"Home Assistant error: {e}"

    def ha_list_entities(self, domain: Optional[str] = None) -> str:
        if not self.ha_url or not self.ha_token:
            return "Home Assistant not configured."
        try:
            url = f"{self.ha_url}/api/states"
            headers = {"Authorization": f"Bearer {self.ha_token}"}
            response = requests.get(url, headers=headers, timeout=10)
            entities = response.json()
            if domain:
                entities = [e for e in entities if e['entity_id'].startswith(domain)]
            output = [f"Home Assistant Entities ({len(entities)} total):"]
            for e in entities[:20]:
                friendly = e['attributes'].get('friendly_name', e['entity_id'])
                output.append(f"  {e['entity_id']}: {e['state']} ({friendly})")
            return "\n".join(output)
        except Exception as e:
            return f"HA list error: {e}"

    def http_device(self, url: str, method: str = "GET", payload: Optional[Dict] = None) -> str:
        try:
            if method.upper() == "GET":
                response = requests.get(url, timeout=10)
            else:
                response = requests.post(url, json=payload, timeout=10)
            return f"Device response: {response.status_code}\n{response.text[:500]}"
        except Exception as e:
            return f"HTTP device error: {e}"

    def create_scene(self, scene_name: str, actions: List[Dict]) -> str:
        if 'scenes' not in self.config:
            self.config['scenes'] = {}
        self.config['scenes'][scene_name] = actions
        self._save_config()
        return f"Scene '{scene_name}' created with {len(actions)} actions."

    def activate_scene(self, scene_name: str) -> str:
        scene = self.config.get('scenes', {}).get(scene_name)
        if not scene:
            return f"Scene '{scene_name}' not found."
        results = []
        for action in scene:
            platform = action.get('platform')
            if platform == 'hue':
                result = self.control_light(action['device'], action['action'], **action.get('params', {}))
            elif platform == 'ha':
                result = self.ha_call_service(action['domain'], action['service'], action['entity_id'], action.get('data'))
            else:
                result = f"Unknown platform: {platform}"
            results.append(result)
        return f"Scene '{scene_name}' activated:\n" + "\n".join(results)

    def list_scenes(self) -> str:
        scenes = self.config.get('scenes', {})
        if not scenes:
            return "No scenes saved."
        output = ["Saved Scenes:"]
        for name, actions in scenes.items():
            output.append(f"  🎬 {name}: {len(actions)} actions")
        return "\n".join(output)
