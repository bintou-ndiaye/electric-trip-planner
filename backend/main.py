from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from zeep import Client

from backend.services.charging_client import get_nearby_stations
from backend.services.graphql_client import get_vehicles
from backend.services.maps_client import get_route


app = FastAPI(
    title="Electric Trip Planner API",
    description="API de planification de trajets électriques",
    version="1.0.0"
)

SOAP_URL = "http://127.0.0.1:8001/?wsdl"


# -----------------------------
# Modèles de données
# -----------------------------

class TripRequest(BaseModel):
    distance_km: float = Field(gt=0)
    autonomy_km: float = Field(gt=0)
    average_speed_kmh: float = Field(gt=0)
    charging_time_min: float = Field(ge=0)


class RouteRequest(BaseModel):
    start_lat: float = Field(ge=-90, le=90)
    start_lon: float = Field(ge=-180, le=180)
    end_lat: float = Field(ge=-90, le=90)
    end_lon: float = Field(ge=-180, le=180)


# -----------------------------
# Accueil
# -----------------------------

@app.get("/")
def home():
    return {
        "message": "Bienvenue sur Electric Trip Planner",
        "documentation": "/docs",
        "interface": "/frontend/"
    }


# -----------------------------
# Service SOAP
# -----------------------------

@app.post("/api/trips/calculate")
def calculate_trip(trip: TripRequest):
    try:
        client = Client(SOAP_URL)

        duration = client.service.calculate_trip_time(
            trip.distance_km,
            trip.autonomy_km,
            trip.average_speed_kmh,
            trip.charging_time_min
        )

        return {
            "distance_km": trip.distance_km,
            "estimated_duration_hours": float(duration),
            "estimated_duration_minutes": round(float(duration) * 60, 2),
            "message": "Calcul effectué avec SOAP"
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Erreur du service SOAP : {str(error)}"
        )


# -----------------------------
# API REST des bornes IRVE
# -----------------------------

@app.get("/api/charging-stations")
def charging_stations(
    latitude: float,
    longitude: float,
    radius_km: float = 10
):
    if not -90 <= latitude <= 90:
        raise HTTPException(400, "Latitude invalide")

    if not -180 <= longitude <= 180:
        raise HTTPException(400, "Longitude invalide")

    if not 0 < radius_km <= 100:
        raise HTTPException(400, "Rayon : entre 0 et 100 km")

    try:
        stations = get_nearby_stations(
            latitude,
            longitude,
            radius_km
        )

        return {
            "count": len(stations),
            "radius_km": radius_km,
            "stations": stations,
            "source": "ODRÉ - Bornes IRVE"
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Erreur API IRVE : {str(error)}"
        )


# -----------------------------
# API GraphQL Chargetrip
# -----------------------------

@app.get("/api/vehicles")
def get_vehicle_catalog(search: str = ""):
    try:
        vehicles = get_vehicles(search)

        return {
            "count": len(vehicles),
            "vehicles": vehicles,
            "source": "Chargetrip GraphQL"
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Erreur Chargetrip : {str(error)}"
        )


# -----------------------------
# API REST OpenRouteService
# -----------------------------

@app.post("/api/routes")
def calculate_route(route: RouteRequest):
    try:
        result = get_route(
            route.start_lat,
            route.start_lon,
            route.end_lat,
            route.end_lon
        )

        return result

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Erreur de calcul d'itinéraire : {str(error)}"
        )


# -----------------------------
# Interface web Leaflet
# -----------------------------

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/frontend",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend"
)
