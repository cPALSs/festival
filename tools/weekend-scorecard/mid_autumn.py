"""Mid-Autumn variant of the weekend scorecard: Saturday-only lantern nights around Mid-Autumn Day.

Loaded by score.py when principles.json has "kind": "mid-autumn". Season JSON fields:
  festival, maf_day (Mid-Autumn Day, ISO date), offsets (Saturdays relative to the first Saturday on/after it),
  close ("21:30" public close), lat/lon/tz_offset_hours (optional), gpf (Giant Pumpkin Festival Saturday;
  default = first Saturday of October), peers (other Mid-Autumn events), note (shown under the lead).
The config folder may hold climate.json with "heat_2_9pm_by_mmdd" (mean °F, 2-9 PM).
"""
import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path

SYNODIC = 29.530588853
NEW_MOON = datetime(2000, 1, 6, 18, 14)  # UTC reference new moon


def saturday_on_or_after(d):
    return d + timedelta((5 - d.weekday()) % 7)


def first_monday(year, month):
    d = date(year, month, 1)
    return d + timedelta((0 - d.weekday()) % 7)


def utc_offset(d):
    """Pacific: -7 from the second Sunday of March to the first Sunday of November, else -8."""
    start = date(d.year, 3, 8) + timedelta((6 - date(d.year, 3, 8).weekday()) % 7)
    end = date(d.year, 11, 1) + timedelta((6 - date(d.year, 11, 1).weekday()) % 7)
    return -7 if start <= d < end else -8


def sun_times(d, lat=38.41, lon=-121.37):
    """(sunset, civil dusk) as local hours (NOAA approximation, ±~3 min)."""
    n = d.timetuple().tm_yday
    g = 2 * math.pi / 365 * (n - 1 + 0.5)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    decl = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
    out = []
    for zen in (90.833, 96.0):
        ha = math.degrees(math.acos(math.cos(math.radians(zen)) / (math.cos(math.radians(lat)) * math.cos(decl)) - math.tan(math.radians(lat)) * math.tan(decl)))
        utc_min = 720 - 4 * (lon - ha) - eqt
        out.append(utc_min / 60 + utc_offset(d))
    return tuple(out)


def hm(h):
    m = int(round(h * 60))
    return f"{(m // 60 - 1) % 12 + 1}:{m % 60:02d} {'PM' if m >= 720 else 'AM'}"


def moon_age(d, hour_local=20.5):
    t = datetime(d.year, d.month, d.day) + timedelta(hours=hour_local - utc_offset(d))
    return ((t - NEW_MOON).total_seconds() / 86400) % SYNODIC


def moon(sat, close_h):
    """(score, why): is a bright moon up during lantern hours? Waxing and full moons are up at dusk;
    after full, moonrise slips ~50 min a night past sunset."""
    age = moon_age(sat)
    illum = (1 - math.cos(2 * math.pi * age / SYNODIC)) / 2
    sunset, _ = sun_times(sat)
    full = SYNODIC / 2
    pct = round(illum * 100)
    if age <= full + 0.5:
        if age < 4:
            return 0, f"Thin crescent ({pct}% lit), sets early in the evening"
        return round(5 * illum), f"{'Full' if age > full - 1 else 'Waxing'} moon, {pct}% lit, already up at dusk"
    rise = sunset + (age - full) * 50 / 60
    if rise <= close_h - 0.75:
        return round(5 * illum), f"{pct}% lit, rises about {hm(rise)}"
    if age > SYNODIC - 3:
        return 0, f"Near new moon ({pct}% lit)"
    if rise >= 24:
        return 0, f"{pct}% lit, rises after midnight"
    return (1 if illum > 0.75 else 0), f"{pct}% lit but rises about {hm(rise)}, near or after the {hm(close_h)} close"


def near_score(days):
    for limit, s in ((3, 5), (6, 4), (10, 3), (14, 2), (17, 1)):
        if abs(days) <= limit:
            return s
    return 0


def dusk_score(lantern_h):
    return max(0, min(5, round((lantern_h - 1.1) * 5 / 1.2)))


def heat_score(f):
    for limit, s in ((76, 5), (78, 4), (80, 3), (82, 2), (84, 1)):
        if f <= limit:
            return s
    return 0


SIZE = {"small": 0.5, "medium": 1, "large": 2}


def peers_score(sat, peers):
    """Same-day peer = 3 points of pressure, ±1 day = 2, ±2-3 days = 1; times draw size; ×1.5 in Elk Grove;
    ×0.5 if the date is only projected from an earlier year."""
    hits, pressure = [], 0.0
    for p in peers:
        gap = abs((date.fromisoformat(p["date"]) - sat).days)
        base = {0: 3, 1: 2, 2: 1, 3: 1}.get(gap, 0)
        if not base:
            continue
        w = base * SIZE.get(p.get("draw", "medium"), 1) * (1.5 if p.get("elk_grove") else 1) * (0.5 if p.get("projected") else 1)
        pressure += w
        d = date.fromisoformat(p["date"])
        hits.append(f"{p['name']} ({p['host']}, {d:%a %b} {d.day}{f", projected from {p['projected']}" if p.get('projected') else ''})")
    return max(0, min(5, int(5 - pressure + 0.5))), "; ".join(hits) or "No Mid-Autumn peer within 3 days"


def gpf_saturday(season, year):
    return date.fromisoformat(season["gpf"]) if season.get("gpf") else saturday_on_or_after(date(year, 10, 1))


def gpf_score(sat, season):
    g = gpf_saturday(season, sat.year)
    wk = (sat - g).days // 7
    src = "" if season.get("gpf") else ", projected: first Saturday of October as in 2024–2026"
    if wk == 0:
        return 0, f"Giant Pumpkin Festival weekend ({g:%b} {g.day}{src}): ~75K in Elk Grove; Elk Grove Regional Park is closed to us"
    if wk == -1:
        return 2, f"Weekend before the Giant Pumpkin Festival ({g:%b} {g.day}{src}): vendors and families stretched"
    if wk == 1:
        return 3, f"Weekend after the Giant Pumpkin Festival ({g:%b} {g.day}{src}): residual fatigue"
    return 5, ""


def labor_day(sat):
    ld = first_monday(sat.year, 9)
    return (1, f"Labor Day weekend (Mon {ld:%b} {ld.day}): travel and last-of-summer plans") if sat == ld - timedelta(2) else (5, "")


def tests_score(sat, season):
    """SAT / ACT on our Saturday: an official or anticipated date costs 2, a projected one 1. None when the
    season lists no test dates (factor left out)."""
    tests = season.get("tests")
    if tests is None:
        return None, "Test dates not published yet; left out"
    hits = [t for t in tests if t["date"] == sat.isoformat()]
    score = 5 - sum(1 if t.get("projected") else 2 for t in hits)
    return score, "; ".join(f"{t['name']} ({t['source']})" for t in hits)


def load_peers(config, season):
    """Season JSON "peers" wins; else peers.json, projecting a missing year moon-relative from the latest known one."""
    if "peers" in season:
        return season["peers"]
    p = Path(config) / "peers.json"
    if not p.exists():
        return []
    cfg = json.loads(p.read_text())
    maf = date.fromisoformat(season["maf_day"])
    year = str(maf.year)
    anchor = saturday_on_or_after(maf)
    out = []
    for e in cfg["events"]:
        if year in e["dates"]:
            out.append(dict(e, date=e["dates"][year]))
            continue
        known = max(y for y in e["dates"] if y in cfg["maf_days"])
        shift = anchor - saturday_on_or_after(date.fromisoformat(cfg["maf_days"][known]))
        out.append(dict(e, date=(date.fromisoformat(e["dates"][known]) + shift).isoformat(), projected=known))
    return out


def load_heat(config):
    p = Path(config) / "climate.json"
    return json.loads(p.read_text()).get("heat_2_9pm_by_mmdd", {}) if p.exists() else {}


def close_hours(season):
    h, m = season.get("close", "21:30").split(":")
    return int(h) + int(m) / 60


def score_saturday(offset, season, heat, peers=None):
    maf = date.fromisoformat(season["maf_day"])
    sat = saturday_on_or_after(maf) + timedelta(weeks=offset)
    close_h = close_hours(season)
    sunset, dusk = sun_times(sat, season.get("lat", 38.41), season.get("lon", -121.37))
    lantern = close_h - dusk
    hf = heat.get(f"{sat:%m-%d}")
    notes = {
        "moon_near": f"{abs((sat - maf).days)} days {'before' if sat < maf else 'after'} Mid-Autumn Day",
        "dusk": f"Sunset {hm(sunset)}, civil dusk {hm(dusk)}: {lantern:.1f} h of lantern light before the {hm(close_h)} close",
        "heat": f"Mean {hf}°F from 2 to 9 PM (1991–2025)" if hf is not None else "",
    }
    scores = {"moon_near": near_score((sat - maf).days), "dusk": dusk_score(lantern),
              "heat": None if hf is None else heat_score(hf)}
    for k, fn in (("moon_night", lambda: moon(sat, close_h)), ("peers", lambda: peers_score(sat, peers or [])),
                  ("gpf", lambda: gpf_score(sat, season)), ("labor_day", lambda: labor_day(sat)), ("tests", lambda: tests_score(sat, season))):
        scores[k], notes[k] = fn()
    return sat, scores, notes


def label(sat):
    return f"Sat {sat:%b} {sat.day}"


def rel(o):
    return "Mid-Autumn week" if o == 0 else f"{o:+d} wk"


def total(scores, weights):
    have = {k: w for k, w in weights.items() if scores.get(k) is not None}
    den = 5 * sum(have.values())
    return int(100 * sum(scores[k] * w for k, w in have.items()) / den + 0.5) if den else 0


def season_view(season, cfg, heat, config):
    peers = load_peers(config, season)
    rows = [score_saturday(o, season, heat, peers) for o in season["offsets"]]
    maf = date.fromisoformat(season["maf_day"])
    lead = f"Mid-Autumn Day falls on {maf:%A, %B} {maf.day}, {maf.year}." + (f" {season['note']}" if season.get("note") else "")
    notes = {k: {label(s): n[k] for s, _, n in rows if n.get(k)} for k in cfg["factors"]}
    return {"festival": season["festival"], "year": str(maf.year), "lead": lead, "notes": notes,
            "weekends": [{"label": label(s), "rel": rel(o), "anchor": o == 0, "scores": sc} for o, (s, sc, _) in zip(season["offsets"], rows)]}


def html_page(seasons, cfg, config, title=None):
    import importlib.util
    spec = importlib.util.spec_from_file_location("fsn_score", Path(__file__).parent / "score.py")
    score = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(score)
    heat = load_heat(config)
    data = {"seasons": [season_view(s, cfg, heat, config) for s in seasons], "factors": cfg["factors"], "lenses": cfg["lenses"],
            "unit": "Saturday", "note": cfg.get("note", "")}
    return score.fill_template(data, cfg, title)


def report(season, cfg, config):
    heat, peers = load_heat(config), load_peers(config, season)
    rows = [score_saturday(o, season, heat, peers) for o in season["offsets"]]
    head = [label(s) for s, _, _ in rows]

    def table(first, lines):
        out = [f"| {first} | " + " | ".join(head) + " |", "|---" * (len(head) + 1) + "|"]
        return out + [f"| {n} | " + " | ".join(v) + " |" for n, v in lines]

    factors, group = [], None
    for k, f in cfg["factors"].items():
        if f.get("group") and f["group"] != group:
            group = f["group"]
            factors.append((f"**{group}**", [""] * len(rows)))
        factors.append((f["label"], ["no data" if sc[k] is None else str(sc[k]) for _, sc, _ in rows]))
    lenses = [(n, [str(total(sc, w)) for _, sc, _ in rows]) for n, w in cfg["lenses"].items()]
    why = []
    for k, f in cfg["factors"].items():
        for s, _, n in rows:
            if n.get(k):
                why.append(f"| {f['label']} | {label(s)} | {n[k]} |")
    out = [f"# {season['festival']} Saturday scorecard", "",
           "Generated by the Festival Organizer Resource weekend scorecard (`tools/weekend-scorecard/score.py`, Mid-Autumn variant); "
           f"edit the JSON, not this file. Mid-Autumn Day: {season['maf_day']}. {cfg.get('note', '')}", "",
           "## Factors (0–5, higher is better)", ""] + table("Factor", factors)
    out += ["", "## Totals by weighting (% of maximum)", ""] + table("Weighting", lenses)
    out += ["", "## Why each score", "", "| Factor | Saturday | Note |", "|---|---|---|"] + why
    out += ["", "## Where each factor comes from", "", "| Factor | Principle | Voice | Source | Status |", "|---|---|---|---|---|"]
    out += [f"| {f['label']} | {f['principle']} | {f['voice']} | {f['source']} | {f['status']} |" for f in cfg["factors"].values()]
    return "\n".join(out) + "\n"
