"""Model estimate for the days before station collection began (Open-Meteo historical forecast API).
Writes docs/data/<STATION>_model.csv, hourly, Cyprus local time. Not station data."""
import csv, json, os, urllib.request, urllib.parse
from datetime import date

DATA = os.path.join(os.path.dirname(__file__), "..", "docs", "data")
SITES = {"KILANI": (34.843888, 32.844472, 927), "MALLIA": (34.815875, 32.785242, 636)}
START, END = "2026-10-01", date.today().isoformat()
COLS = ["time", "t", "rh", "rain", "rad", "wind10"]

for code, (lat, lon, elev) in SITES.items():
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon, "elevation": elev, "start_date": START, "end_date": END,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,shortwave_radiation,wind_speed_10m",
        "timezone": "Asia/Nicosia", "wind_speed_unit": "ms"})
    with urllib.request.urlopen("https://historical-forecast-api.open-meteo.com/v1/forecast?" + q, timeout=120) as r:
        h = json.load(r)["hourly"]
    with open(os.path.join(DATA, f"{code}_model.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS)
        for row in zip(h["time"], h["temperature_2m"], h["relative_humidity_2m"], h["precipitation"], h["shortwave_radiation"], h["wind_speed_10m"]):
            if row[1] is None: continue
            w.writerow([row[0].replace("T", " ")] + list(row[1:]))
    print(code, len(h["time"]), "hours")

files = sorted(x for x in os.listdir(DATA) if x.endswith(".csv"))
p = os.path.join(DATA, "index.json"); idx = json.load(open(p)) if os.path.exists(p) else {}
idx["files"] = files; json.dump(idx, open(p, "w"), indent=1)
