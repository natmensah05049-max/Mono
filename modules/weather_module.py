class WeatherModule:
    """Weather information for MONO."""
    def get_weather(self, location: str) -> str:
        return f"Weather for {location}: Sunny, 25°C"
