# Weekend scorecard

Score candidate festival weekends factor by factor (0–5), then let each organizer set their own weights. Built for Lunar New Year (Tết-relative weekends); the config format works for any holiday-anchored season.

MIT, part of [Festival Organizer Resource](https://github.com/cPALSs/festival) · site guide: [festival.cpalss.com/weekend-scorecard.html](https://festival.cpalss.com/weekend-scorecard.html)

## Quick start

```bash
cd tools/weekend-scorecard
python3 score.py --config examples/greater-sacramento-lny lny-2028.json            # Markdown tables
python3 score.py --config examples/greater-sacramento-lny --html out.html \
  lny-2028.json lny-2029.json lny-2030.json                                         # interactive page
python3 test_score.py
```

No dependencies beyond Python 3.

## Config folder

| File | What |
|------|------|
| `principles.json` | Factors (label, principle, voice, source, status) and preset weightings |
| `precedent.json` | Tết-relative precedent scale with the events behind it |
| `competition.json` | Tết-relative competing-draw scale (other events' estimated attendance) |
| `climate.json` | Wet-weekend rate by ISO week for your venue |
| `lny-YYYY.json` | One season: Tết date, Super Bowl date, weekend offsets, known school/exam weekends |

MLK and Presidents Day weekends are filled in for any year. Season entries override them.

## Outputs

- Markdown: per-factor table, totals per preset weighting, and where each factor comes from.
- HTML: one self-contained page with a year switcher, a weight slider per factor, presets, and notes on hover.

Scales are proposals. Weights are a judgment call; the page exists so people can see each other's.

## Mid-Autumn variant

`"kind": "mid-autumn"` in `principles.json` loads `mid_autumn.py`: Saturday-only candidates around Mid-Autumn Day
(`maf_day` in the season JSON), scored on moon proximity, moon in the sky during lantern hours, lantern time after
civil dusk, afternoon heat (`climate.json` → `heat_2_9pm_by_mmdd`), Mid-Autumn peers (`peers.json`, projected
moon-relative when a year's date isn't known), the Giant Pumpkin Festival and Labor Day. Example:
`examples/greater-sacramento-mid-autumn/`.
