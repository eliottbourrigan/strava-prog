import time
from datetime import datetime

import httpx

from app.config import settings

STRAVA_AUTH_URL = "https://www.strava.com/oauth/authorize"
STRAVA_TOKEN_URL = "https://www.strava.com/oauth/token"
STRAVA_API = "https://www.strava.com/api/v3"


def get_authorize_url() -> str:
    params = {
        "client_id": settings.strava_client_id,
        "redirect_uri": settings.strava_redirect_uri,
        "response_type": "code",
        "scope": "read,activity:read_all",
    }
    qs = "&".join(f"{k}={v}" for k, v in params.items())
    return f"{STRAVA_AUTH_URL}?{qs}"


async def exchange_code(code: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            STRAVA_TOKEN_URL,
            data={
                "client_id": settings.strava_client_id,
                "client_secret": settings.strava_client_secret,
                "code": code,
                "grant_type": "authorization_code",
            },
        )
        resp.raise_for_status()
        return resp.json()


async def refresh_access_token(refresh_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            STRAVA_TOKEN_URL,
            data={
                "client_id": settings.strava_client_id,
                "client_secret": settings.strava_client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            },
        )
        resp.raise_for_status()
        return resp.json()


async def ensure_valid_token(user) -> str:
    """Return a valid access token, refreshing if expired."""
    if user.token_expires_at and user.token_expires_at < int(time.time()):
        data = await refresh_access_token(user.refresh_token)
        user.access_token = data["access_token"]
        user.refresh_token = data["refresh_token"]
        user.token_expires_at = data["expires_at"]
    return user.access_token


async def fetch_activities(access_token: str, after: int = 0) -> list[dict]:
    """Fetch all Run activities from Strava (paginated)."""
    activities: list[dict] = []
    page = 1
    per_page = 100

    async with httpx.AsyncClient() as client:
        while True:
            resp = await client.get(
                f"{STRAVA_API}/athlete/activities",
                headers={"Authorization": f"Bearer {access_token}"},
                params={"page": page, "per_page": per_page, "after": after},
            )
            resp.raise_for_status()
            batch = resp.json()
            if not batch:
                break
            for act in batch:
                if act.get("type") == "Run":
                    activities.append({
                        "strava_activity_id": act["id"],
                        "date": datetime.fromisoformat(act["start_date_local"].replace("Z", "+00:00")),
                        "distance": act["distance"],
                        "time": act["moving_time"],
                        "raw_name": act.get("name", ""),
                    })
            if len(batch) < per_page:
                break
            page += 1

    return activities
