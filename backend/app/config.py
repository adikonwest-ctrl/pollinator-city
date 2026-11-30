from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("POLLINATOR_DATA_DIR", str(BASE_DIR / "data"))).resolve()

CITY_SLUG = os.getenv("CITY_SLUG", "almaty")
CITY_NAME = os.getenv("CITY_NAME", "Алматы")
CITY_CENTER_LAT = float(os.getenv("CITY_CENTER_LAT", "43.238949"))
CITY_CENTER_LNG = float(os.getenv("CITY_CENTER_LNG", "76.889709"))

API_TITLE = "Pollinator City API"
API_VERSION = "0.1.0"
