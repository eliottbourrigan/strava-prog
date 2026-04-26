# Strava Progression

Application minimaliste de visualisation de la progression en course à pied, basée sur la loi de Riegel.

## Démarrage rapide

```bash
# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate          # Windows

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
# Copier .env et renseigner les clés Strava (https://www.strava.com/settings/api)
cp .env.example .env

# Lancer le serveur
uvicorn app.main:app --reload --port 8000
```

L'application est accessible sur `http://localhost:8000`.

## Configuration Strava

1. Créer une application sur https://www.strava.com/settings/api
2. Renseigner `STRAVA_CLIENT_ID` et `STRAVA_CLIENT_SECRET` dans `.env`
3. Configurer l'URI de callback : `http://localhost:8000/auth/callback`

## Stack

- **Backend** : Python, FastAPI, SQLAlchemy, SQLite
- **Frontend** : HTML, CSS, HTMX, Alpine.js, Chart.js
- **Auth** : OAuth 2.0 Strava
