from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User, Friend, Activity

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory="app/templates")


def _get_user(request: Request, db: Session):
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.get(User, user_id)


def _friends_list(user_id: int, db: Session) -> list[User]:
    links = db.query(Friend).filter(Friend.user_id == user_id).all()
    ids = [f.friend_id for f in links]
    return db.query(User).filter(User.id.in_(ids)).all() if ids else []


@router.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    user = _get_user(request, db)
    activity_count = 0
    if user:
        activity_count = db.query(Activity).filter(Activity.user_id == user.id).count()
    return templates.TemplateResponse(request, "home.html", {
        "user": user,
        "activity_count": activity_count,
        "tab": "home",
    })


@router.get("/friends", response_class=HTMLResponse)
async def friends_page(request: Request, db: Session = Depends(get_db)):
    user = _get_user(request, db)
    if not user:
        return templates.TemplateResponse(request, "home.html", {
            "user": None,
            "activity_count": 0,
            "tab": "home",
        })

    return templates.TemplateResponse(request, "friends.html", {
        "user": user,
        "friends": _friends_list(user.id, db),
        "tab": "friends",
    })


@router.post("/friends/search", response_class=HTMLResponse)
async def search_users(request: Request, db: Session = Depends(get_db)):
    user = _get_user(request, db)
    if not user:
        return HTMLResponse(status_code=401)

    form = await request.form()
    query = form.get("q", "").strip().lstrip("@")

    results = []
    message = ""
    if query:
        results = (
            db.query(User)
            .filter(
                User.id != user.id,
                (User.strava_username.ilike(f"%{query}%")) | (User.name.ilike(f"%{query}%")),
            )
            .limit(10)
            .all()
        )
        if not results:
            message = "Aucun utilisateur trouvé. Ton ami doit d'abord se connecter une fois."

    already = {f.friend_id for f in db.query(Friend).filter(Friend.user_id == user.id).all()}

    return templates.TemplateResponse(request, "friends.html", {
        "user": user,
        "friends": _friends_list(user.id, db),
        "search_results": results,
        "already_following": already,
        "search_query": query,
        "message": message,
        "tab": "friends",
    })


@router.post("/friends/follow/{friend_id}", response_class=HTMLResponse)
async def follow_user(friend_id: int, request: Request, db: Session = Depends(get_db)):
    user = _get_user(request, db)
    if not user:
        return HTMLResponse(status_code=401)

    exists = (
        db.query(Friend)
        .filter(Friend.user_id == user.id, Friend.friend_id == friend_id)
        .first()
    )
    if not exists:
        db.add(Friend(user_id=user.id, friend_id=friend_id))
        db.commit()

    return templates.TemplateResponse(request, "friends.html", {
        "user": user,
        "friends": _friends_list(user.id, db),
        "tab": "friends",
    })


@router.post("/friends/remove/{friend_id}", response_class=HTMLResponse)
async def remove_friend(friend_id: int, request: Request, db: Session = Depends(get_db)):
    user = _get_user(request, db)
    if not user:
        return HTMLResponse(status_code=401)

    link = (
        db.query(Friend)
        .filter(Friend.user_id == user.id, Friend.friend_id == friend_id)
        .first()
    )
    if link:
        db.delete(link)
        db.commit()

    return templates.TemplateResponse(request, "friends.html", {
        "user": user,
        "friends": _friends_list(user.id, db),
        "tab": "friends",
    })


@router.get("/duel", response_class=HTMLResponse)
async def duel_page(request: Request, db: Session = Depends(get_db)):
    user = _get_user(request, db)
    if not user:
        return templates.TemplateResponse(request, "home.html", {
            "user": None,
            "activity_count": 0,
            "tab": "home",
        })

    return templates.TemplateResponse(request, "duel.html", {
        "user": user,
        "friends": _friends_list(user.id, db),
        "tab": "duel",
    })


@router.get("/about", response_class=HTMLResponse)
async def about_page(request: Request, db: Session = Depends(get_db)):
    user = _get_user(request, db)
    return templates.TemplateResponse(request, "about.html", {
        "user": user,
        "tab": "about",
    })
