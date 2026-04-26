from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.db import Base, engine, SessionLocal
from app.models import Activity
from app.performance import level_for_activity
from app.routers import auth, pages, api


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _recalculate_levels()
    yield


def _recalculate_levels():
    """Recompute all activity levels so formula changes apply immediately."""
    db = SessionLocal()
    try:
        for act in db.query(Activity).all():
            act.level = level_for_activity(act.distance, act.time)
        db.commit()
    finally:
        db.close()


app = FastAPI(title="Strava Progression", lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(pages.router)
app.include_router(api.router)
