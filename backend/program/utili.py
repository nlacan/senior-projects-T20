import requests


def fetch_weather(location: str) -> dict | None:
    """
    Fetches current weather from Open-Meteo for a location string (e.g., 'Dresden, Germany').
    Returns a normalized dict or None if the location cannot be geocoded or the request fails.
    """
    city = location.split(",", 1)[0].strip()
    if not city:
        return None

    try:
        geo_res = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "en"},
            timeout=10,
        )
        geo_res.raise_for_status()
        results = geo_res.json().get("results") or []
        if not results:
            return None

        lat = results[0]["latitude"]
        lon = results[0]["longitude"]

        weather_res = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m",
                "temperature_unit": "fahrenheit",
                "wind_speed_unit": "mph",
            },
            timeout=10,
        )
        weather_res.raise_for_status()
        current = weather_res.json().get("current") or {}

        return {
            "temperature": current.get("temperature_2m"),
            "feels_like": current.get("apparent_temperature"),
            "unit": "F",
            "humidity": current.get("relative_humidity_2m"),
            "wind_speed": current.get("wind_speed_10m"),
        }
    except requests.RequestException:
        return None

