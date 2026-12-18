
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

API_URL = "https://api.chargetrip.io/graphql"

CLIENT_ID = os.getenv("CHARGETRIP_CLIENT_ID")
APP_ID = os.getenv("CHARGETRIP_APP_ID")


def get_vehicles(search=""):

    if not CLIENT_ID or not APP_ID:
        raise RuntimeError(
            "Identifiants Chargetrip absents du fichier .env"
        )

    query = """
    query {
        vehicleList(size: 20, page: 0) {
            id
            naming {
                make
                model
                version
            }
            battery {
                usable_kwh
            }
            range {
                chargetrip_range {
                    worst
                    best
                }
            }
        }
    }
    """

    headers = {
        "Content-Type": "application/json",
        "x-client-id": CLIENT_ID,
        "x-app-id": APP_ID
    }

    response = requests.post(
        API_URL,
        json={"query": query},
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    if "errors" in result:
        raise RuntimeError(
            f"Erreur GraphQL : {result['errors']}"
        )

    return result.get("data", {}).get("vehicleList", [])
