from typing import Dict, Optional


class HomeAutomation:
    """Control smart home devices for MONO."""

    def __init__(self):
        self.devices: Dict[str, str] = {}

    def control_light(self, name: str, state: str) -> str:
        self.devices[name] = state
        return f"Hue Light '{name}' set to {state}."

    def set_thermostat(self, temp: int) -> str:
        return f"Thermostat set to {temp}°C."

    def status(self) -> str:
        return f"Devices: {self.devices}"
