"""Poll the Cyprus Department of Meteorology open-data XML and append new 10-minute
readings for the chosen stations to docs/data/<STATION>_<YYYY-MM>.csv.

Run once:          python scripts/collect.py
Run in a loop:     python scripts/collect.py --minutes 55 --every 300
"""
import argparse, csv, json, os, sys, time, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

URL = "https://www.dom.org.cy/AWS/OpenData/CyDoM.xml"
STATIONS = ["KILANI", "MALLIA"]
DATA = os.path.join(os.path.dirname(__file__), "..", "docs", "data")
FIELDS = {  # observation_name in the XML -> column
    "Air Temperature (1.2m)": "t",
    "Extreme Day Max. Temp.": "tmax_day",
    "Extreme Day Min. Temp.": "tmin_day",
    "Relative Humidity (1.2m)": "rh",
    "Accumulated Rainfall (10 min.)": "rain",
    "Global Radiation": "rad",
    "Wind Speed (2m)": "wind2",
    "Wind Speed (10m)": "wind10",
    "Soil Temperature": "soil",
}
COLS = ["time"] + list(dict.fromkeys(FIELDS.values()))


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "vineyard-weather-collector (github actions)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def parse(raw):
    root = ET.fromstring(raw)
    out = {}
    for obs in root.iter("observations"):
        code = (obs.findtext("station_code") or "").strip()
        if code not in STATIONS:
            continue
        stamp = (obs.findtext("date_time") or "").replace("(Local Time)", "").strip()
        try:
            t = datetime.strptime(stamp, "%Y-%m-%d %H:%M")
        except ValueError:
            continue
        row = {"time": t.strftime("%Y-%m-%d %H:%M")}
        for o in obs.iter("observation"):
            col = FIELDS.get((o.findtext("observation_name") or "").strip())
            if col:
                row[col] = (o.findtext("observation_value") or "").strip()
        out[code] = row
    return out


def append(code, row):
    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, f"{code}_{row['time'][:7]}.csv")
    seen = set()
    if os.path.exists(path):
        with open(path, newline="") as f:
            seen = {r["time"] for r in csv.DictReader(f)}
    if row["time"] in seen:
        return False
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)
    return True


def index():
    files = sorted(x for x in os.listdir(DATA) if x.endswith(".csv"))
    with open(os.path.join(DATA, "index.json"), "w") as f:
        json.dump({"stations": STATIONS, "files": files, "updated": datetime.now().strftime("%Y-%m-%d %H:%M")}, f, indent=1)


def once():
    try:
        rows = parse(fetch())
    except Exception as e:  # network hiccup: try again next round
        print("fetch failed:", e, file=sys.stderr)
        return 0
    n = sum(append(c, r) for c, r in rows.items())
    print(datetime.now().strftime("%H:%M"), {c: r["time"] for c, r in rows.items()}, "new:", n)
    return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=0)
    ap.add_argument("--every", type=int, default=300)
    a = ap.parse_args()
    end = time.time() + a.minutes * 60
    once()
    while time.time() + a.every < end:
        time.sleep(a.every)
        once()
    index()
