import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.heigit.org/openrouteservice/v2/directions/driving-car/geojson"

def get_route(start_lat, start_lon, end_lat, end_lon):
    api_key = os.getenv("OPENROUTESERVICE_API_KEY")

    if not api_key:
        raise RuntimeError("Clé OpenRouteService absente du fichier .env")

    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json"
    }

    data = {
        "coordinates": [
            [start_lon, start_lat],
            [end_lon, end_lat]
        ],
        "instructions": False
    }

    response = requests.post(
        API_URL,
        json=data,
        headers=headers,
        timeout=45
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("features"):
        raise ValueError("Aucun itinéraire trouvé.")

    feature = result["features"][0]
    summary = feature["properties"]["summary"]

    return {
        "geometry": feature["geometry"],
        "distance_km": round(summary["distance"] / 1000, 2),
        "duration_min": round(summary["duration"] / 60, 2),
        "source": "OpenRouteService"
    }
