from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.strava_client import get_authorize_url, exchange_code
from app.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/strava")
async def login_strava():
    return RedirectResponse(get_authorize_url())


@router.get("/callback")
async def strava_callback(request: Request, code: str, db: Session = Depends(get_db)):
    data = await exchange_code(code)

    athlete = data["athlete"]
    strava_id = athlete["id"]

    user = db.query(User).filter(User.strava_id == strava_id).first()
    if user is None:
        user = User(
            name=f"{athlete.get('firstname', '')} {athlete.get('lastname', '')}".strip(),
            email=None,
            strava_id=strava_id,
            strava_username=athlete.get("username", ""),
        )
        db.add(user)

    user.access_token = data["access_token"]
    user.refresh_token = data["refresh_token"]
    user.token_expires_at = data["expires_at"]
    user.strava_username = athlete.get("username", user.strava_username)
    user.name = f"{athlete.get('firstname', '')} {athlete.get('lastname', '')}".strip() or user.name
    db.commit()
    db.refresh(user)

    request.session["user_id"] = user.id
    return RedirectResponse(settings.base_url + "/", status_code=302)


@router.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=302)
