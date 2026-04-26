from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    BigInteger,
)
from sqlalchemy.orm import relationship

from app.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    password = Column(String, nullable=True)
    strava_id = Column(BigInteger, unique=True, nullable=False)
    strava_username = Column(String, nullable=True)
    access_token = Column(String, nullable=True)
    refresh_token = Column(String, nullable=True)
    token_expires_at = Column(Integer, nullable=True)

    activities = relationship("Activity", back_populates="user", cascade="all, delete-orphan")
    friends = relationship(
        "User",
        secondary="friends",
        primaryjoin="User.id == Friend.user_id",
        secondaryjoin="User.id == Friend.friend_id",
        viewonly=True,
    )


class Friend(Base):
    __tablename__ = "friends"
    __table_args__ = (
        UniqueConstraint("user_id", "friend_id", name="uq_user_friend"),
    )

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    friend_id = Column(Integer, ForeignKey("users.id"), nullable=False)


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    strava_activity_id = Column(BigInteger, nullable=False)
    date = Column(DateTime, nullable=False)
    distance = Column(Float, nullable=False)  # metres
    time = Column(Float, nullable=False)       # seconds
    level = Column(Float, nullable=True)
    raw_name = Column(String, nullable=True)

    user = relationship("User", back_populates="activities")

    __table_args__ = (
        UniqueConstraint("user_id", "strava_activity_id", name="uq_user_activity"),
    )
