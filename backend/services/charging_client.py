
import requests
import math

API_URL = (
    "https://odre.opendatasoft.com/"
    "api/explore/v2.1/catalog/datasets/"
    "bornes-irve/records"
)


def calculate_distance(lat1, lon1, lat2, lon2):
    """Calcule la distance entre deux coordonnées GPS en km."""
    radius = 6371

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    return 2 * radius * math.asin(math.sqrt(a))


def get_nearby_stations(latitude, longitude, radius_km=10):

    # Création d'une zone de recherche GPS approximative.
    lat_delta = radius_km / 111
    lon_delta = radius_km / (
        111 * max(abs(math.cos(math.radians(latitude))), 0.01)
    )

    where = (
        f"consolidated_latitude >= {latitude - lat_delta} "
        f"AND consolidated_latitude <= {latitude + lat_delta} "
        f"AND consolidated_longitude >= {longitude - lon_delta} "
        f"AND consolidated_longitude <= {longitude + lon_delta}"
    )

    params = {
        "where": where,
        "limit": 100
    }

    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()

    records = response.json().get("results", [])

    stations = []

    for record in records:
        lat = record.get("consolidated_latitude")
        lon = record.get("consolidated_longitude")

        if lat is None or lon is None:
            continue

        distance = calculate_distance(
            latitude, longitude, lat, lon
        )

        if distance <= radius_km:
            stations.append({
                "name": record.get("nom_station"),
                "operator": record.get("nom_operateur"),
                "commune": record.get("consolidated_commune"),
                "latitude": lat,
                "longitude": lon,
                "distance_km": round(distance, 2),
                "access": record.get("condition_acces"),
                "free": record.get("gratuit")
            })

    stations.sort(key=lambda station: station["distance_km"])

    return stations
