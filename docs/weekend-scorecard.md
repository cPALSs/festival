---
title: Weekend Scorecard
layout: default
---

Organizers weigh festival weekends differently. One cares most about spending, another about family time, another about the weather. The **Weekend Scorecard** shows every factor's score on its own, so people can see where they disagree before anyone adds the scores up. Then each person sets their own weights and watches the totals move.

**[Open the Greater Sacramento LNY example (2028–2030)](weekend-scorecard/greater-sacramento-lny.html)** · **[Mid-Autumn variant (2027–2029)](weekend-scorecard/greater-sacramento-mid-autumn.html)**

## How it works

Each candidate weekend, from two weeks before Tết to three weeks after, gets a 0–5 score per factor (higher is better). Weights run 0–5 per factor, and the total is the percent of the maximum. A factor with no data for a weekend is left out of that weekend's total instead of counting as zero.

| Factor | What it rewards |
|--------|-----------------|
| Spending capture | Earlier weekends, before holiday spending is gone |
| Family time | Weekends away from families' own Tết gatherings; after Tết beats before |
| Super Bowl | Weekends without the Super Bowl |
| Valentine's product | Only on Valentine's weekend: a date-night offer that draws couples. Weight 0 by default |
| Super Bowl product | Only on Super Bowl weekend: a strong offer for the sports crowd (e.g. a Tết Tailgate) that offsets the Super Bowl factor. Weight 0 by default |
| Roll-up | Room for smaller events before yours ([P1](principles.html)) |
| Afterglow | Room for events after yours ([P1](principles.html)) |
| Close to Tết | Weekends near Tết, before it becomes a distant memory |
| Precedent | Weekends where the region's LNY / Chinese New Year celebrations have historically landed |
| LNY competition | Less competing draw from other Lunar New Year events that weekend (attendance, not event counts). Pulls against precedent |
| Mardi Gras competition | Away from the weekend before Fat Tuesday and from the local Mardi Gras parade (or its usual window when the date isn't out) |
| 3-day holiday weekend | Not MLK Day or Presidents Day weekend, if families travel. Weight 0 by default: the evidence is thin |
| Dry odds | Lower wet-weekend rate for that week of the year |
| School / exams | Clear of SAT/ACT and known exam weekends |

Every scale is a **proposal**. Change it in the JSON, not in the page.

## Run it for your festival

```bash
git clone https://github.com/cPALSs/festival.git
cd festival/tools/weekend-scorecard
python3 score.py --config examples/greater-sacramento-lny --html my-scorecard.html lny-2028.json lny-2029.json lny-2030.json
```

## Mid-Autumn variant

Lantern festivals pick a **Saturday** near Mid-Autumn Day, not a weekend near Tết. Set `"kind": "mid-autumn"` in `principles.json` and the scorer switches factors:

| Factor | What scores high |
|---|---|
| Close to Mid-Autumn Day | Fewer days from the 15th of the 8th lunar month |
| Moon in the sky | A bright moon up during lantern hours. After full, moonrise slips ~50 minutes a night, so the Saturday a few days *after* Mid-Autumn often has no moon until after close |
| Lantern time after dusk | More time between civil dusk and the public close |
| Afternoon heat | Cooler 2–9 PM climatology (smoke and air quality are a week-of call) |
| Mid-Autumn peers | Fewer other Mid-Autumn events within three days, weighted by draw and same-city |
| Giant Pumpkin Festival | Away from the region's big early-October festival weekend |
| Labor Day weekend | Not Labor Day weekend |
| SAT / ACT Saturday | No national SAT or ACT that Saturday (left out until a year's dates are known) |

```
python3 score.py --config examples/greater-sacramento-mid-autumn --html out.html mid-autumn-2027.json mid-autumn-2028.json mid-autumn-2029.json
```

Copy `examples/greater-sacramento-lny/` to make your own config: your season dates, your precedent and competition maps, your climate table. Tool: [github.com/cPALSs/festival/tree/main/tools/weekend-scorecard](https://github.com/cPALSs/festival/tree/main/tools/weekend-scorecard)

## Related

- [Auspicious Date Picker](auspicious-date-picker.html): venue inventory first, then score
- [LNY weekend booking decision engine](lny/weekend-booking-decision-engine.html): the source of the Tết-proximity, weather and school scales
- [Principles](principles.html): P1 roll-up calendar
