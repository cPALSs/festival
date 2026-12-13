#!/usr/bin/env python3
"""Festival Season Network weekend scorecard: score candidate weekends factor by factor (0-5).

A config folder holds principles.json (factors + preset weightings), precedent.json (Tết-relative
precedent scale), climate.json (wet-weekend rate by ISO week) and one season JSON per year.

Usage:
  score.py --config examples/greater-sacramento-lny lny-2028.json [-o out.md]
  score.py --config examples/greater-sacramento-lny --html scorecard.html lny-2028.json lny-2029.json
"""
import html as _html
import json
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
CONFIG = HERE / "examples" / "greater-sacramento-lny"

ROOM = {0: 0, 1: 2, 2: 4, 3: 5}  # season weekends before (roll-up) or after (afterglow) ours


def load_wet(config=None):
    p = Path(config or CONFIG) / "climate.json"
    return {int(k): v for k, v in json.loads(p.read_text())["wet_by_iso_week"].items()} if p.exists() else {}


def saturday_on_or_after(d):
    return d + timedelta((5 - d.weekday()) % 7)


def nth_monday(year, month, n):
    d = date(year, month, 1)
    return d + timedelta((0 - d.weekday()) % 7) + timedelta(weeks=n - 1)


def school_notes(season, year):
    """Season JSON entries win; MLK and Presidents Day weekends are filled in for any year."""
    out = {
        (nth_monday(year, 1, 3) - timedelta(2)).isoformat(): {"score": 3, "why": "MLK holiday weekend"},
        (nth_monday(year, 2, 3) - timedelta(2)).isoformat(): {"score": 3, "why": "Presidents Day travel"},
    }
    out.update(season.get("school", {}))
    return out


def _scale(name, config=None):
    p = Path(config or CONFIG) / name
    return {int(k): v for k, v in json.loads(p.read_text())["scale"].items()} if p.exists() else {}


def load_precedent(config=None):
    return _scale("precedent.json", config)


def load_competition(config=None):
    return _scale("competition.json", config)


def score_weekend(offset, season, precedent=None, wet_by_week=None, competition=None):
    precedent = load_precedent() if precedent is None else precedent
    competition = load_competition() if competition is None else competition
    wet_by_week = load_wet() if wet_by_week is None else wet_by_week
    lny = date.fromisoformat(season["lny"])
    sat = saturday_on_or_after(lny) + timedelta(weeks=offset)
    year = sat.year
    first = saturday_on_or_after(date(year, 1, 8))                     # first weekend clear of New Year
    # Season closes the last weekend of February, or Tết + 3 weeks when Tết is late (2026: SF parade at +2)
    last = max(saturday_on_or_after(date(year, 3, 1)) - timedelta(weeks=1), saturday_on_or_after(lny) + timedelta(weeks=3))
    before = max(0, (sat - first).days // 7)
    after = max(0, (last - sat).days // 7)
    far = min(abs(offset), 3)
    family = {0: 0, 1: 3 if offset > 0 else 2, 2: 4, 3: 5}[far]
    wet = wet_by_week.get(sat.isocalendar()[1])
    sb = season.get("super_bowl")
    on_sb = bool(sb) and date.fromisoformat(sb) in (sat, sat + timedelta(1))
    return sat, {
        "spending": max(0, min(5, 3 - offset)),
        "family": family,
        "superbowl": 0 if on_sb else 5,
        "sb_product": 5 if on_sb else None,  # only applies on Super Bowl weekend
        "rollup": ROOM[min(before, 3)],
        "afterglow": ROOM[min(after, 3)],
        "tet_near": round({0: 3, 1: 2, 2: 1 if offset > 0 else 0}.get(abs(offset), 0) * 5 / 3),
        "precedent": precedent.get(offset, {}).get("score"),
        "competition": competition.get(offset, {}).get("score"),
        "weather": None if wet is None else (5 if wet <= 35 else 3 if wet <= 45 else 0),
        "school": school_notes(season, year).get(sat.isoformat(), {}).get("score", 5),
    }


def total(scores, weights):
    """Percent of the maximum, skipping factors with no data."""
    have = {k: w for k, w in weights.items() if scores.get(k) is not None}
    den = 5 * sum(have.values())
    return int(100 * sum(scores[k] * w for k, w in have.items()) / den + 0.5) if den else 0  # half up, like the page


def label(sat):
    sun = sat + timedelta(1)
    return f"{sat:%b} {sat.day}–{sun.day}" if sun.month == sat.month else f"{sat:%b} {sat.day}–{sun:%b} {sun.day}"


def rel(offset):
    return "Tết weekend" if offset == 0 else f"{offset:+d} wk"


def report(season, cfg, config=None):
    prec, wet, comp = load_precedent(config), load_wet(config), load_competition(config)
    rows = [score_weekend(o, season, prec, wet, comp) for o in season["offsets"]]
    head = [label(s) for s, _ in rows]

    def table(first, lines):
        out = [f"| {first} | " + " | ".join(head) + " |", "|---" * (len(head) + 1) + "|"]
        return out + [f"| {n} | " + " | ".join(v) + " |" for n, v in lines]

    factors = [(f["label"], [("n/a" if k == "sb_product" else "no data") if s[k] is None else str(s[k]) for _, s in rows]) for k, f in cfg["factors"].items()]
    lenses = [(n, [str(total(s, w)) for _, s in rows]) for n, w in cfg["lenses"].items()]
    out = [f"# {season['festival']} weekend scorecard", "",
           f"Generated by the Festival Season Network weekend scorecard (`tools/weekend-scorecard/score.py`); edit the JSON, not this file. Tết: {season['lny']}. "
           "Park availability and community-event collisions are not scored. "
           "Build the interactive version (adjustable weights) with `--html`.", "",
           "## Factors (0–5, higher is better)", ""] + table("Factor", factors)
    out += ["", "## Totals by weighting (% of maximum)", ""] + table("Weighting", lenses)
    out += ["", "## Where each factor comes from", "", "| Factor | Principle | Voice | Source | Status |", "|---|---|---|---|---|"]
    out += [f"| {f['label']} | {f['principle']} | {f['voice']} | {f['source']} | {f['status']} |" for f in cfg["factors"].values()]
    return "\n".join(out) + "\n"


def season_view(season, cfg, prec, wet, comp):
    rows = [score_weekend(o, season, prec, wet, comp) for o in season["offsets"]]
    notes = {k: {} for k in cfg["factors"]}
    sb = season.get("super_bowl")
    for o, (sat, _) in zip(season["offsets"], rows):
        if o in prec:
            notes["precedent"][label(sat)] = prec[o]["basis"]
        if o in comp and "competition" in notes:
            notes["competition"][label(sat)] = comp[o]["basis"]
        why = school_notes(season, sat.year).get(sat.isoformat(), {}).get("why")
        if why:
            notes["school"][label(sat)] = why
        if sb and date.fromisoformat(sb) in (sat, sat + timedelta(1)):
            notes["superbowl"][label(sat)] = "Super Bowl Sunday" + (f" ({season['super_bowl_note']})" if season.get("super_bowl_note") else "")
            notes["sb_product"][label(sat)] = "Our sports-crowd product offsets the Super Bowl factor on this weekend"
        else:
            notes["sb_product"][label(sat)] = "Not a Super Bowl weekend, so this factor doesn't apply and is left out"
    return {
        "festival": season["festival"], "lny": season["lny"], "lny_note": season.get("lny_note", ""),
        "weekends": [{"label": label(s), "rel": rel(o), "scores": sc} for o, (s, sc) in zip(season["offsets"], rows)],
        "notes": notes,
    }


def html_page(seasons, cfg, config=None, title=None):
    prec, wet, comp = load_precedent(config), load_wet(config), load_competition(config)
    data = {"seasons": [season_view(s, cfg, prec, wet, comp) for s in seasons], "factors": cfg["factors"], "lenses": cfg["lenses"]}
    tpl = (HERE / "scorecard.template.html").read_text()
    title = title or cfg.get("title") or "Weekend scorecard"
    return tpl.replace("__TITLE__", _html.escape(title)).replace(
        "__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


def main(argv):
    args = list(argv)
    config = CONFIG
    if "--config" in args:
        i = args.index("--config")
        config = Path(args[i + 1])
        del args[i:i + 2]
    cfg = json.loads((config / "principles.json").read_text())
    if args and args[0] == "--html":
        out, files = args[1], args[2:]
        Path(out).write_text(html_page([json.loads((config / f).read_text()) for f in files], cfg, config))
        return
    text = report(json.loads((config / args[0]).read_text()), cfg, config)
    if "-o" in args:
        Path(args[args.index("-o") + 1]).write_text(text)
    else:
        print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
