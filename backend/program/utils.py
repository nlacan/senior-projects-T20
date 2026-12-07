# program/utils.py
import requests

def fetch_weather(location):
    # Handle "City, Country" or just "City"
    parts = [part.strip() for part in location.split(",")]
    city = parts[0]
    country = parts[1].lower() if len(parts) > 1 else None

    # 1. Search by city name (fetch up to 5 matches in case multiple cities share the name)
    geo_url = "https://open-meteo.com"
    geo_res = requests.get(geo_url, params={"name": city, "count": 5}, timeout=5).json()

    results = geo_res.get("results")
    if not results:
        return None

    # 2. If a country was provided, find the matching country; otherwise take the top result
    match = results[0]
    if country:
        for item in results:
            if item.get("country", "").lower() == country or item.get("country_code", "").lower() == country:
                match = item
                break

    lat = match["latitude"]
    lon = match["longitude"]

    # 3. Fetch current weather using the exact forecast endpoint
    weather_url = "https://open-meteo.com"
    weather_res = requests.get(
        weather_url,
        params={"latitude": lat, "longitude": lon, "current_weather": True},
        timeout=5
    ).json()

    return weather_res.get("current_weather")