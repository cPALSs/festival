---
title: Weather Risk Monitor
layout: default
---

Outdoor festivals need a **cancel / modify call** when NWS products hit the venue — without pretending software can make the call alone.

**Weather Risk Monitor** (open-source cancel aid) pulls live **National Weather Service** alerts and forecast for a GPS point and recommends a **posture**:

| Posture | Meaning |
|---------|---------|
| **clear** | Proceed; keep monitoring |
| **modified** | Continue with protections (ponding watch; pause rides/inflatables in active rain) |
| **severe_cancel** | Director + incident command should huddle for cancel or early close |

**Humans cancel.** Do not auto-post public or vendor cancel notices from a cron job or agent without a named lock.

## Try it

Clone the open-source repo and run the script (no API key):

```bash
git clone https://github.com/cPALSs/festival.git
cd festival/tools/weather-cancel-aid
python3 nws_cancel_aid.py --venue venues/eglny-elk-grove.json
```

Any US venue:

```bash
python3 nws_cancel_aid.py --lat YOUR_LAT --lon YOUR_LON --name "Your park"
```

- Tool + policy defaults: [github.com/cPALSs/festival/tree/main/tools/weather-cancel-aid](https://github.com/cPALSs/festival/tree/main/tools/weather-cancel-aid)
- Worked example (Flood + Wind Advisory day): [2026-11-18 Sacramento Valley storm](https://github.com/cPALSs/festival/blob/main/tools/weather-cancel-aid/examples/2026-11-18-sacramento-valley-storm.md)

## Open-hours call (hour by hour)

Rain at 5 AM shouldn't cancel a festival that opens at 11. `open_hours_call.py` scores one festival day over its **open hours only**, using the NWS hourly gridpoint forecast (rain chance, rain amount, wind, gusts, thunder) plus active alerts. It returns **RUN**, **WATCH**, **CANCEL** or **NO FORECAST YET** (the hourly grid reaches about 7 days out).

```bash
python3 open_hours_call.py --venue venues/eglny-elk-grove.json --date 2027-02-13 \
  --policy policy.open-hours.example.json --save-raw runs/raw.json
python3 open_hours_call.py --replay runs/raw.json --date 2027-02-13 --policy your-policy.json
```

- Set your open window and thresholds in a copy of [`policy.open-hours.example.json`](https://github.com/cPALSs/festival/blob/main/tools/weather-cancel-aid/policy.open-hours.example.json).
- `--save-raw` / `--replay` let you rerun a past day against a new policy. Replay a few past festival days before trusting your thresholds.
- Optional `cancel_if_any.rain_gust_min_hours` (default 1): how many open hours the rain-plus-gusts pair must last before it triggers CANCEL.

## Tell the public

Keep a public weather page with a plain status your team sets by hand, for example **Planning · Watch · On · On with changes · Day canceled**, next to a live forecast for the venue. Worked example: [eglny.com/weather](https://eglny.com/weather/). The tool can suggest a status; a person confirms it before it goes public.

## Keep these local

Your own cancel thresholds, who gets alerted, and draft notices to vendors and the public stay in your team's private files. Fork the public defaults, don't publish your internal policy.

## Default thresholds (forkable)

Starting defaults (tune in `policy.defaults.json`):

- **Cancel-band:** NWS Warnings, Wind Advisory (or forecast wind ≥ **25 mph**), thunderstorm / flash-flood style hazards
- **Modified:** Flood Advisory, high near-term precip chance, light rain language without cancel-tier wind
- **Clear:** otherwise

These track common outdoor Tết practice in Greater Sacramento; they are **not** legal, AHJ, or insurance advice. Replace with your own policy JSON.

## For AI agents

After clone, start at [AGENTS.md](https://github.com/cPALSs/festival/blob/main/AGENTS.md). Agents must run the script (or paste live NWS JSON) — never invent forecasts — and draft a decision-aid brief only.

## Related on this site

- [Homepage toolkit](/)
- [Auspicious Date Picker](auspicious-date-picker.html)
- [Weekend Scorecard](weekend-scorecard.html)
- [Food Menu Curator](food-menu-curator.html)
- [Plan with AI](plan-with-ai.html)
