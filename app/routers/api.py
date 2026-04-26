from fastapi import APIRouter, Request, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User, Activity, Friend
from app.strava_client import ensure_valid_token, fetch_activities
from app.performance import level_for_activity, build_progression

router = APIRouter(prefix="/api", tags=["api"])


def _current_user(request: Request, db: Session) -> User:
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


@router.post("/sync")
async def sync_activities(request: Request, db: Session = Depends(get_db)):
    user = _current_user(request, db)
    token = await ensure_valid_token(user)
    db.commit()  # persist refreshed tokens

    raw = await fetch_activities(token)

    for act_data in raw:
        existing = (
            db.query(Activity)
            .filter(
                Activity.user_id == user.id,
                Activity.strava_activity_id == act_data["strava_activity_id"],
            )
            .first()
        )
        if existing:
            continue
        lvl = level_for_activity(act_data["distance"], act_data["time"])
        activity = Activity(
            user_id=user.id,
            strava_activity_id=act_data["strava_activity_id"],
            date=act_data["date"],
            distance=act_data["distance"],
            time=act_data["time"],
            level=lvl,
            raw_name=act_data["raw_name"],
        )
        db.add(activity)

    db.commit()
    return {"synced": len(raw)}


def _progression_for_user(user_id: int, db: Session) -> dict:
    activities = db.query(Activity).filter(Activity.user_id == user_id).all()
    act_dicts = [
        {
            "id": a.id,
            "date": a.date,
            "distance": a.distance,
            "time": a.time,
            "level": a.level,
            "raw_name": a.raw_name or "",
        }
        for a in activities
    ]
    prog = build_progression(act_dicts)
    return {
        "all_points": [
            {
                "date": p.date.isoformat(),
                "level": round(p.level, 4),
                "in_range": p.in_range,
                "distance": p.distance,
                "time": p.time,
                "name": p.raw_name,
            }
            for p in prog["all_points"]
        ],
        "pb_points": [
            {
                "date": p.date.isoformat(),
                "level": round(p.level, 4),
            }
            for p in prog["pb_points"]
        ],
        "wr_10k_level": round(prog["wr_10k_level"], 4),
    }


@router.get("/me/progression")
async def my_progression(request: Request, db: Session = Depends(get_db)):
    user = _current_user(request, db)
    return _progression_for_user(user.id, db)


@router.get("/duel/{friend_id}")
async def duel_data(friend_id: int, request: Request, db: Session = Depends(get_db)):
    user = _current_user(request, db)
    is_friend = (
        db.query(Friend)
        .filter(Friend.user_id == user.id, Friend.friend_id == friend_id)
        .first()
    )
    if not is_friend:
        raise HTTPException(status_code=403, detail="Not a friend")

    return {
        "me": _progression_for_user(user.id, db),
        "friend": _progression_for_user(friend_id, db),
    }
