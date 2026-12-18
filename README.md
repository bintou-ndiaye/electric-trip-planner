# Electric Trip Planner

Application web de planification de trajets en voiture électrique.

Projet réalisé dans le cadre du mini-projet d'Architectures Orientées Services du Master 2.

## 1. Présentation

Electric Trip Planner permet de préparer un trajet en voiture électrique entre un point de départ et une destination.

Le projet combine plusieurs architectures et services :

- **SOAP** : calcul du temps estimé du trajet avec prise en compte de l'autonomie et du temps de recharge.
- **REST – Open Data IRVE** : recherche de bornes de recharge à proximité.
- **REST – OpenRouteService** : calcul d'itinéraire.
- **GraphQL – Chargetrip** : récupération du catalogue de véhicules électriques et de leurs caractéristiques.
- **API REST du projet** : exposition des fonctionnalités sous forme de réponses JSON.

## 2. Technologies

| Élément | Technologie |
|---|---|
| Langage | Python 3.10 |
| API REST | FastAPI |
| Service SOAP | Spyne |
| Client SOAP | Zeep |
| Serveur SOAP | Waitress |
| Serveur web | Uvicorn |
| API GraphQL | Chargetrip |
| Bornes de recharge | Open Data IRVE |
| Itinéraires | OpenRouteService |
| Carte | Leaflet / OpenStreetMap |
| Interface | HTML, CSS, JavaScript |

## 3. Architecture

```text
electric-trip-planner/
│
├── backend/
│   ├── main.py
│   ├── services/
│   │   ├── charging_client.py
│   │   ├── graphql_client.py
│   │   └── maps_client.py
│   └── soap/
│       └── calculation_service.py
│
├── frontend/
│   └── index.html
│
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### Rôle des fichiers

- `backend/main.py` : application FastAPI et points d'accès REST.
- `backend/soap/calculation_service.py` : service SOAP de calcul du temps de trajet.
- `backend/services/charging_client.py` : communication avec l'API IRVE.
- `backend/services/graphql_client.py` : communication avec Chargetrip.
- `backend/services/maps_client.py` : communication avec OpenRouteService.
- `frontend/index.html` : interface web et carte interactive.
- `.env.example` : modèle de configuration des clés API.

## 4. Installation

### Prérequis

- Python 3.10 ou supérieur.
- Git.
- Identifiants API Chargetrip.
- Clé API OpenRouteService.

### Récupération du projet

```bash
git clone URL_DU_DEPOT_GITHUB
cd electric-trip-planner
```

### Création de l'environnement Python

Sous Windows :

```powershell
py -3.10 -m venv venv310
.\venv310\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Configuration

Créer un fichier `.env` à la racine du projet à partir de `.env.example`, puis renseigner les identifiants :

```env
CHARGETRIP_CLIENT_ID=VOTRE_CLIENT_ID
CHARGETRIP_APP_ID=VOTRE_APP_ID
OPENROUTESERVICE_API_KEY=VOTRE_CLE_API
```

Ne jamais publier le fichier `.env`, car il contient des informations confidentielles.

## 5. Démarrage

Deux services doivent fonctionner simultanément.

### Terminal 1 : service SOAP

À la racine du projet :

```powershell
python -m waitress --listen=0.0.0.0:8001 backend.soap.calculation_service:wsgi_application
```

WSDL :

`http://127.0.0.1:8001/?wsdl`

### Terminal 2 : API REST

À la racine du projet :

```powershell
python -m uvicorn backend.main:app --reload --port 8000
```

Documentation interactive :

`http://127.0.0.1:8000/docs`

Interface web :

`http://127.0.0.1:8000/frontend/`

## 6. Principaux points d'accès REST

| Méthode | Route | Fonction |
|---|---|---|
| GET | `/` | Présentation de l'API |
| GET | `/docs` | Documentation interactive |
| GET | `/api/vehicles` | Récupération des véhicules |
| GET | `/api/charging-stations` | Recherche des bornes |
| POST | `/api/routes` | Calcul d'un itinéraire |
| POST | `/api/trips/calculate` | Calcul du temps via SOAP |

Les paramètres et formats des requêtes sont consultables dans `/docs`.

## 7. Fonctionnement général

1. L'utilisateur sélectionne un véhicule électrique.
2. Les caractéristiques du véhicule sont récupérées depuis Chargetrip via GraphQL.
3. Il indique le départ et la destination.
4. OpenRouteService calcule l'itinéraire.
5. Les bornes de recharge à proximité de la destination sont récupérées depuis les données IRVE.
6. Le service SOAP estime le temps de trajet en fonction de la distance, de l'autonomie et du temps de recharge.
7. L'interface affiche les informations et l'itinéraire sur une carte interactive.

## 8. Sécurité

Les clés API sont stockées dans un fichier `.env` local.

Le fichier `.env` est exclu du dépôt Git grâce au `.gitignore`.

Le fichier `.env.example` fournit uniquement les noms des variables nécessaires, sans révéler les identifiants.

## 9. État du projet

Le fonctionnement local des différents services a été testé.

La publication sur GitHub et le déploiement distant dans le cloud restent à finaliser.
