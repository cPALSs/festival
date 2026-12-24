---
title: Weekend Scorecard
layout: default
redirect_from:
  - /auspicious-date-picker.html
crumb_parent: Toolkit
crumb_parent_url: /toolkit
---

Organizers weigh festival weekends differently. One cares most about spending, another about family time, another about the weather. The **Weekend Scorecard** shows every factor's score on its own, so people can see where they disagree before anyone adds the scores up. Then each person sets their own weights and watches the totals move.

**[Open the Greater Sacramento LNY example (2028–2030)](weekend-scorecard/greater-sacramento-lny)** · **[Mid-Autumn variant (2027–2029)](weekend-scorecard/greater-sacramento-mid-autumn)**

*This page replaces the Auspicious Date Picker: the same method (venue first, then holiday-relative evidence, not vibes), now with every factor scored and weighted in the open.*

## Start with what the venue will allow

**Only score weekends the venue will permit.** Preference and research sit downstream of inventory. If the available set is empty, escalate the venue; do not invent a date the park cannot hold. Autumn hosts also check [Venue factors](autumn/venue-factors) before asking the park for inventory.

## Pick your season

| Season | Candidates | Decision engine | Worked example |
|--------|------------|-----------------|----------------|
| **Lunar New Year** | Weekends from 2 before Tết to 3 after | [LNY weekend booking](lny/weekend-booking-decision-engine) | [Greater Sacramento 2027 (Elk Grove)](lny/weekend-booking-2027-example) |
| **Autumn / Mid-Autumn** | Saturdays from 2 before Mid-Autumn Day to 2 after | [Mid-Autumn weekend booking](autumn/weekend-booking-decision-engine) | [Greater Sacramento 2027](autumn/weekend-booking-2027-example) |

The decision engines hold the reasoning behind each scale; the scorecard below turns it into numbers anyone can re-weight.

## How it works (Lunar New Year)

Each candidate weekend, from two weeks before Tết to three weeks after, gets a 0–5 score per factor (higher is better). Weekends count from the Saturday on or after Tết.

**Which Tết date.** Each season file's Tết date follows Vietnam's lunar calendar (new moon reckoned at UTC+7). From 2006 to 2046, Vietnam and China (UTC+8) disagree only twice, both times because the new moon falls between 11 PM and midnight in Vietnam: 2007 (Tết Sat Feb 17, Chinese New Year Sun Feb 18) and 2030 (Tết Sat Feb 2, Chinese New Year Sun Feb 3). Both Tết dates are Saturdays, so the Tết weekend is the same either way. Communities in California celebrate on the date from Asia's calendars. Working out the new moon in Pacific time instead would put the date a day early in most years, so don't compute it locally. Weights run 0–5 per factor, and the total is the percent of the maximum. A factor with no data for a weekend is left out of that weekend's total instead of counting as zero.

| Factor | What it rewards |
|--------|-----------------|
| Spending capture | Earlier weekends, before holiday spending is gone |
| Family time | Weekends away from families' own Tết gatherings; after Tết beats before |
| Super Bowl | Weekends without the Super Bowl |
| Valentine's product | Only on Valentine's weekend: a date-night offer that draws couples. Weight 0 by default |
| Super Bowl product | Only on Super Bowl weekend: a strong offer for the sports crowd (e.g. a Tết Tailgate) that offsets the Super Bowl factor. Weight 0 by default |
| Roll-up | Room for smaller events before yours ([P1](principles)) |
| Afterglow | Room for events after yours ([P1](principles)) |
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

- [Mid-Autumn weekend booking decision engine](autumn/weekend-booking-decision-engine): the source of the moon, school and collision scales
- [Season Coordinator](season-coordination): how your weekend sits in the regional roll-up
- [Market Landscape](research): who else is already on those dates
- [Weather Risk Monitor](weather-cancel-aid): after you book, watch storm products
- [LNY weekend booking decision engine](lny/weekend-booking-decision-engine): the source of the Tết-proximity, weather and school scales
- [Principles](principles): P1 roll-up calendar
