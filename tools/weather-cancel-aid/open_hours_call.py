#!/usr/bin/env python3
"""Hour-by-hour weather call for one festival day, scored over open hours only.

Reads the NWS gridpoint forecast (hourly rain chance, rain amount, wind, gusts,
thunder) plus active alerts for a venue point, keeps only the hours the
festival is open, and checks them against a policy's cancel thresholds.

Returns one recommendation: RUN, WATCH, CANCEL or NO FORECAST YET, with the reasons.
Humans make the call. This tool never sends anything.

Examples:
  python3 open_hours_call.py --venue venues/eglny-elk-grove.json \
      --date 2027-02-13 --policy my-policy.json
  python3 open_hours_call.py --replay examples/fixtures/2025-02-01-t2.json \
      --policy policy.open-hours.example.json

Policy JSON (see policy.open-hours.example.json):
  open_hours_local        ["10:00", "18:00"]
  cancel_if_any           thresholds; any one met in open hours means CANCEL
  watch_fraction          a reading at this share of a cancel line means WATCH (default 0.75)
  cancel_if_any.rain_gust_min_hours      open hours that must meet the rain+gust pair (default 1)
  cancel_if_any.thunder_chance_pct_min   NWS thunder chance that counts as thunder (default 15)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

BASE = "https://api.weather.gov"
HERE = Path(__file__).resolve().parent
DEFAULT_UA = "festival-season-network-weather-cancel-aid (contact@cpalss.com)"
KMH_TO_MPH = 0.621371
MM_TO_IN = 1 / 25.4

GRID_LAYERS = (
    "probabilityOfPrecipitation",
    "quantitativePrecipitation",
    "windSpeed",
    "windGust",
    "probabilityOfThunder",
    "weather",
)


# ---------- fetching ----------

def get_json(url: str, user_agent: str) -> Any:
    req = urllib.request.Request(
        url, headers={"User-Agent": user_agent, "Accept": "application/geo+json"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_live(lat: float, lon: float, ua: str) -> dict[str, Any]:
    """Pull the raw inputs the scorer needs. Shape matches the replay fixtures."""
    points = get_json(f"{BASE}/points/{lat},{lon}", ua)["properties"]
    grid = get_json(points["forecastGridData"], ua)["properties"]
    alerts_fc = get_json(f"{BASE}/alerts/active?point={lat},{lon}", ua)
    alerts = []
    for feat in alerts_fc.get("features") or []:
        p = feat.get("properties") or {}
        alerts.append({k: p.get(k) for k in (
            "event", "severity", "headline", "onset", "ends", "expires", "effective", "id")})
    return {
        "source": "live",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "grid": {"gridId": points.get("gridId"), "gridX": points.get("gridX"),
                 "gridY": points.get("gridY"), "updateTime": grid.get("updateTime")},
        "layers": {k: grid.get(k) for k in GRID_LAYERS},
        "alerts": alerts,
    }


# ---------- time helpers ----------

_DUR = re.compile(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?)?$")


def parse_valid_time(s: str) -> tuple[datetime, timedelta]:
    start_s, dur_s = s.split("/")
    start = datetime.fromisoformat(start_s.replace("Z", "+00:00"))
    m = _DUR.match(dur_s)
    if not m:
        raise ValueError(f"Unrecognized duration: {dur_s}")
    d, h, mi = (int(x) if x else 0 for x in m.groups())
    return start, timedelta(days=d, hours=h, minutes=mi)


def expand_hourly(layer: dict | None, *, spread: bool = False) -> dict[datetime, Any]:
    """Map each UTC hour to a value. spread=True divides amounts over the interval."""
    out: dict[datetime, Any] = {}
    if not layer:
        return out
    for v in layer.get("values") or []:
        start, dur = parse_valid_time(v["validTime"])
        hours = max(1, int(dur.total_seconds() // 3600))
        val = v.get("value")
        if spread and isinstance(val, (int, float)):
            val = val / hours
        for i in range(hours):
            out[(start + timedelta(hours=i)).astimezone(timezone.utc)] = val
    return out


def open_hours_utc(day: date, open_hours: list[str], tz: str) -> list[datetime]:
    zone = ZoneInfo(tz)
    o = time.fromisoformat(open_hours[0])
    c = time.fromisoformat(open_hours[1])
    t = datetime.combine(day, o, tzinfo=zone)
    end = datetime.combine(day, c, tzinfo=zone)
    hours = []
    while t < end:
        hours.append(t.astimezone(timezone.utc))
        t += timedelta(hours=1)
    return hours


# ---------- scoring ----------

def _num(x: Any) -> float | None:
    return float(x) if isinstance(x, (int, float)) else None


def build_hours(raw: dict, day: date, open_hours: list[str], tz: str,
                thunder_pct_min: float = 15) -> list[dict]:
    L = raw.get("layers") or {}
    pop = expand_hourly(L.get("probabilityOfPrecipitation"))
    qpf = expand_hourly(L.get("quantitativePrecipitation"), spread=True)
    wind = expand_hourly(L.get("windSpeed"))
    gust = expand_hourly(L.get("windGust"))
    thunder_p = expand_hourly(L.get("probabilityOfThunder"))
    wx = expand_hourly(L.get("weather"))
    zone = ZoneInfo(tz)
    rows = []
    for h in open_hours_utc(day, open_hours, tz):
        w = wx.get(h) or []
        thunder_wx = any("thunder" in (c.get("weather") or "") for c in w if isinstance(c, dict))
        tp = _num(thunder_p.get(h))
        rows.append({
            "hour_local": h.astimezone(zone).strftime("%-I %p"),
            "rain_chance_pct": _num(pop.get(h)),
            "rain_in": None if _num(qpf.get(h)) is None else round(_num(qpf.get(h)) * MM_TO_IN, 3),
            "wind_mph": None if _num(wind.get(h)) is None else round(_num(wind.get(h)) * KMH_TO_MPH),
            "gust_mph": None if _num(gust.get(h)) is None else round(_num(gust.get(h)) * KMH_TO_MPH),
            "thunder_chance_pct": tp,
            "thunder": bool(thunder_wx or (tp is not None and tp >= thunder_pct_min)),
        })
    return rows


def _alert_overlaps(a: dict, start: datetime, end: datetime) -> bool:
    def ts(k):
        v = a.get(k)
        return datetime.fromisoformat(v.replace("Z", "+00:00")) if v else None
    on = ts("onset") or ts("effective")
    off = ts("ends") or ts("expires")
    if on and on >= end:
        return False
    if off and off <= start:
        return False
    return True


def score(raw: dict, day: date, policy: dict, tz: str) -> dict[str, Any]:
    oh = policy.get("open_hours_local") or ["10:00", "18:00"]
    c = policy.get("cancel_if_any") or {}
    frac = float(policy.get("watch_fraction", 0.75))
    rows = build_hours(raw, day, oh, tz, float(c.get("thunder_chance_pct_min", 15)))
    window = open_hours_utc(day, oh, tz)
    w_start, w_end = window[0], window[-1] + timedelta(hours=1)

    cancel: list[str] = []
    watch: list[str] = []
    gaps: list[str] = []

    def col(k):
        return [r[k] for r in rows if r[k] is not None]

    for k, label in (("rain_chance_pct", "rain chance"), ("rain_in", "rain amount"),
                     ("wind_mph", "wind"), ("gust_mph", "gusts")):
        missing = sum(1 for r in rows if r[k] is None)
        if missing:
            gaps.append(f"{label}: no forecast yet for {missing} of {len(rows)} open hours")

    # 1. Rain chance together with gusts, in the same hour.
    pmin = c.get("rain_chance_pct_min_with_gust")
    gmin = c.get("gust_mph_min_with_rain")
    if pmin is not None and gmin is not None:
        hit = [r["hour_local"] for r in rows
               if (r["rain_chance_pct"] or 0) >= pmin and (r["gust_mph"] or 0) >= gmin]
        near = [r["hour_local"] for r in rows
                if (r["rain_chance_pct"] or 0) >= pmin * frac and (r["gust_mph"] or 0) >= gmin * frac]
        need = int(c.get("rain_gust_min_hours", 1))
        if len(hit) >= need:
            cancel.append(f"Rain chance {pmin}%+ with gusts {gmin}+ mph at {', '.join(hit)}")
        elif hit:
            watch.append(f"Rain chance {pmin}%+ with gusts {gmin}+ mph at {', '.join(hit)} "
                         f"(under the {need}-hour line)")
        elif near:
            watch.append(f"Rain chance and gusts close to the cancel line at {', '.join(near)}")

    # 2. Rain amount during open hours.
    rmin = c.get("open_hours_rain_inches_min")
    if rmin is not None:
        total = round(sum(col("rain_in")), 2)
        if total > rmin:
            cancel.append(f"{total} in of rain during open hours (cancel line: more than {rmin} in)")
        elif total >= rmin * frac:
            watch.append(f"{total} in of rain during open hours, close to the {rmin} in line")

    # 3. Sustained wind and gusts on their own.
    for key, k, label in (("sustained_wind_mph_min", "wind_mph", "Sustained wind"),
                          ("gust_mph_min", "gust_mph", "Gusts")):
        lim = c.get(key)
        vals = col(k)
        if lim is None or not vals:
            continue
        top = max(vals)
        if top >= lim:
            cancel.append(f"{label} up to {top:.0f} mph (cancel line: {lim} mph)")
        elif top >= lim * frac:
            watch.append(f"{label} up to {top:.0f} mph, close to the {lim} mph line")

    # 4. NWS products and thunder.
    products = [p.lower() for p in c.get("nws_products") or []]
    for a in raw.get("alerts") or []:
        ev = a.get("event") or ""
        if not _alert_overlaps(a, w_start, w_end):
            continue
        if any(p in ev.lower() for p in products) or ev.lower().endswith("warning"):
            cancel.append(f"NWS {ev} in effect")
        else:
            watch.append(f"NWS {ev} in effect")
    if any("thunder" in p for p in products):
        th = [r["hour_local"] for r in rows if r["thunder"]]
        if th:
            cancel.append(f"Thunderstorms possible at {', '.join(th)}")

    no_data = all(r[k] is None for r in rows for k in ("rain_chance_pct", "wind_mph", "gust_mph"))
    if cancel:
        call, because = "CANCEL", cancel
    elif no_data:
        call, because = "NO FORECAST YET", ["NWS hourly data does not reach this day yet"] + watch
    elif watch:
        call, because = "WATCH", watch
    else:
        call, because = "RUN", ["Open-hours forecast is below every cancel line"]
    return {
        "call": call,
        "because": because,
        "watch_signals": watch if cancel else [],
        "complete": not gaps,
        "data_gaps": gaps,
        "open_hours_local": oh,
        "hours": rows,
        "rain_outside_open_hours_ignored": bool(policy.get("ignore_rain_outside_open_hours", True)),
        "policy_id": policy.get("id"),
        "policy_status": policy.get("status"),
    }


# ---------- CLI ----------

def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--venue", type=Path, help="Venue JSON (lat/lon/timezone/user agent)")
    p.add_argument("--date", help="Festival day, YYYY-MM-DD (default: from replay file)")
    p.add_argument("--policy", type=Path, required=True, help="Open-hours policy JSON")
    p.add_argument("--replay", type=Path, help="Score a saved run or fixture instead of fetching")
    p.add_argument("--save-raw", type=Path, help="Write the fetched NWS inputs here, for the record")
    a = p.parse_args(argv)

    policy = load_json(a.policy)
    if a.replay:
        raw = load_json(a.replay)
        venue = raw.get("venue") or {}
    else:
        if not a.venue:
            p.error("--venue is required unless --replay is given")
        venue = load_json(a.venue)
        try:
            raw = fetch_live(venue["lat"], venue["lon"], venue.get("nws_user_agent") or DEFAULT_UA)
        except (urllib.error.URLError, KeyError, ValueError) as e:
            print(json.dumps({"ok": False, "error": f"NWS fetch failed: {e}"}))
            return 1
        raw["venue"] = venue
        if a.save_raw:
            a.save_raw.parent.mkdir(parents=True, exist_ok=True)
            a.save_raw.write_text(json.dumps(raw, indent=1))
    day_s = a.date or raw.get("festival_day")
    if not day_s:
        p.error("--date is required")
    tz = venue.get("timezone") or "America/Los_Angeles"
    out = {"ok": True, "festival_day": day_s, "venue": venue.get("name"),
           "source": raw.get("source"), "fetched_at": raw.get("fetched_at"),
           **score(raw, date.fromisoformat(day_s), policy, tz)}
    json.dump(out, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
