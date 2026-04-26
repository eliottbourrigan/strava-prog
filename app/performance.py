"""
Performance calculation module.

Riegel formula:  T2 = T1 * (D2 / D1) ^ 1.06

Level is an affine scale from 0 to 100:
  - 0   = 3 h for 10 km  (10 800 s)
  - 100 = world record 10 km (26:11 = 1571 s)
  level = 100 * (FLOOR - T_10k) / (FLOOR - WR_10k)

The scale is linear in equivalent 10 km time: faster = higher level,
and the progression curve goes up as you improve.
"""

import math
from dataclasses import dataclass
from datetime import datetime

RIEGEL_EXPONENT = 1.06

# World records (men, as of 2024) — update as needed
WR_10K_SECONDS = 26 * 60 + 11      # Joshua Cheptegei 26:11
WR_HM_SECONDS = 57 * 60 + 30       # Jacob Kiplimo 57:30

FLOOR_10K_SECONDS = 3 * 3600       # 3 h = level 0

MIN_DISTANCE_M = 5_000
MAX_DISTANCE_M = 30_000


def riegel_equivalent_10k(distance_m: float, time_s: float) -> float:
    """Return the equivalent 10 km time (seconds) using Riegel's formula."""
    d_km = distance_m / 1000.0
    return time_s * (10.0 / d_km) ** RIEGEL_EXPONENT


def compute_level(time_10k_s: float) -> float:
    """
    Affine level: 0 at 3 h (10 800 s), 100 at WR (1571 s).
    level = 100 * (FLOOR - T_10k) / (FLOOR - WR)
    """
    if time_10k_s <= 0:
        return 100.0
    return 100.0 * (FLOOR_10K_SECONDS - time_10k_s) / (FLOOR_10K_SECONDS - WR_10K_SECONDS)


def level_for_activity(distance_m: float, time_s: float) -> float:
    t10k = riegel_equivalent_10k(distance_m, time_s)
    return compute_level(t10k)


def wr_10k_level() -> float:
    """Level corresponding to the 10 km world record (always 100)."""
    return compute_level(WR_10K_SECONDS)


def is_in_range(distance_m: float) -> bool:
    return MIN_DISTANCE_M <= distance_m <= MAX_DISTANCE_M


@dataclass
class ProgressionPoint:
    date: datetime
    level: float
    activity_id: int
    in_range: bool
    distance: float = 0.0
    time: float = 0.0
    raw_name: str = ""


def build_progression(activities: list[dict]) -> dict:
    """
    Build the progression data from a list of activity dicts.

    Each dict must have: date, distance, time, level, id.

    Returns {
        "all_points": [ProgressionPoint, ...],    # every activity
        "pb_points":  [ProgressionPoint, ...],     # PB envelope (in-range only)
        "wr_10k_level": float,                      # horizontal line
    }
    """
    sorted_acts = sorted(activities, key=lambda a: a["date"])

    all_points: list[ProgressionPoint] = []
    pb_points: list[ProgressionPoint] = []
    best_level = -math.inf

    for act in sorted_acts:
        in_range = is_in_range(act["distance"])
        lvl = act["level"] if act["level"] is not None else level_for_activity(act["distance"], act["time"])

        pt = ProgressionPoint(
            date=act["date"],
            level=lvl,
            activity_id=act["id"],
            in_range=in_range,
            distance=act["distance"],
            time=act["time"],
            raw_name=act.get("raw_name", ""),
        )
        all_points.append(pt)

        if in_range and lvl > best_level:
            best_level = lvl
            pb_points.append(pt)

    return {
        "all_points": all_points,
        "pb_points": pb_points,
        "wr_10k_level": wr_10k_level(),
    }
