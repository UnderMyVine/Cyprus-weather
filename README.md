# Cyprus vineyard weather

Collects the 10-minute readings of two Cyprus Department of Meteorology stations –
**Kilani** (927 m, upper vineyards) and **Mallia** (636 m, lower vineyards) – from the
department's open data (`https://www.dom.org.cy/AWS/OpenData/CyDoM.xml`) and shows them
on a dashboard (GitHub Pages, folder `docs/`).

- `scripts/collect.py` – polls the open data, appends new readings to `docs/data/<STATION>_<YYYY-MM>.csv`
- `.github/workflows/collect.yml` – runs the collector every hour (each run polls for ~55 min)
- `docs/index.html` – the dashboard: now, last 7 days, totals since collection began, and the department's live graphs

To add a station, add its code (as in the open-data file, e.g. `PRODROMOS`) to `STATIONS` in `collect.py`
and to the buttons in `docs/index.html`.

Data: Cyprus Department of Meteorology – raw, not quality-controlled.
