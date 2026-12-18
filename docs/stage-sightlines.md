---
title: Stage and tent sightlines
layout: default
description: A 3D planning tool for how far back an audience can see a stage, with the tent, the gap, the seating rows, and the heads of the people in front all in the picture.
---

Before you pay for a tent, a stage, and 300 chairs, check who can see the show. **Stage and tent sightlines** is a small 3D model: set the stage, the tent, the gap between them, and the heights, and it colors every chair by whether the person in it can see each performer. Seated heads in the rows ahead block the view, the way they do on the day.

**How to use it.** Drag to rotate the view. Pick a row and a chair, then press **Seat view** to stand in that chair at eye level and look at the stage. Switch *Performers on* to **ground in front of the stage** to test lion dance and anything else that happens at floor level.

<div class="fr-sl" markdown="0">
<div id="sl-wrap"><canvas id="sl-cv"></canvas></div>
<div class="fr-sl-views" id="sl-views">
  <button type="button" data-v="orbit" class="on">Orbit</button><button type="button" data-v="top">Top</button><button type="button" data-v="side">Side</button><button type="button" data-v="seat">Seat view (eye level)</button><span class="fr-sl-sep"></span><button type="button" data-v="orbit" data-az="-0.7">Rear left</button><button type="button" data-v="orbit" data-az="0.7">Rear right</button><button type="button" data-v="orbit" data-az="-2.44">Front left</button><button type="button" data-v="orbit" data-az="2.44">Front right</button>
</div>
<div class="fr-sl-pads">
  <div class="fr-sl-pad"><div class="fr-sl-padtitle">Stage</div>
    <label class="fr-sl-padw">Width <b id="v-sw"></b><input id="sw" type="range" min="16" max="60" step="2" value="32"></label>
    <div class="fr-sl-padbody"><div class="fr-sl-padbox"><div class="fr-sl-rect fr-sl-rect-stage" id="rect-stage"></div></div>
    <label class="fr-sl-padd">Depth <b id="v-sd"></b><input id="sd" type="range" min="12" max="40" step="2" value="24" orient="vertical"></label></div></div>
  <div class="fr-sl-pad"><div class="fr-sl-padtitle">Tent gable end</div>
    <label class="fr-sl-padw">Width <b id="v-tw"></b><input id="tw" type="range" min="20" max="60" step="2" value="40"></label>
    <div class="fr-sl-padbody fr-sl-gablebody">
      <label class="fr-sl-padd">Eave <b id="v-ev"></b><input id="eave" type="range" min="7" max="12" step="0.5" value="8"></label>
      <div class="fr-sl-padbox"><svg id="gable-svg" viewBox="0 0 220 130" preserveAspectRatio="xMidYMax meet" aria-label="Tent gable end to scale"><line x1="0" y1="124" x2="220" y2="124" stroke="#b9b2a4"/><polygon id="gable-poly" fill="rgba(192,57,43,.15)" stroke="#c0392b" stroke-width="2" points=""/></svg></div>
      <label class="fr-sl-padd">Peak <b id="v-pk"></b><input id="peak" type="range" min="10" max="24" step="0.5" value="13"></label>
    </div></div>
</div>
<div class="fr-sl-grid">
  <label>Tent length: <b id="v-tl"></b><input id="tl" type="range" min="20" max="100" step="2" value="60"></label>
  <label>Gap, stage to tent: <b id="v-gap"></b><input id="gap" type="range" min="0" max="40" step="1" value="20"></label>
  <label>Stage deck height: <b id="v-sh"></b><input id="sh" type="range" min="0" max="8" step="0.5" value="4"></label>
  <label>Performers on: <select id="pon"><option value="stage">The stage deck</option><option value="ground">Ground in front of the stage</option></select></label>
  <div class="fr-sl-field">Eye height <input type="hidden" id="eye" value="3.75"><span class="fr-sl-toggle" id="eye-tg" role="group" aria-label="Eye height"><button type="button" class="on" data-v="3.75" aria-pressed="true">Sitting</button><button type="button" data-v="5.5" aria-pressed="false">Standing</button></span></div>
</div>
<input type="hidden" id="row" value="9"><input type="hidden" id="chair" value="13">
<div class="fr-sl-mapwrap"><div class="fr-sl-maphead">Pick your seat: <b id="v-row"></b>, <b id="v-chair"></b></div><canvas id="sl-map" class="fr-sl-map" aria-label="Seat map: click a chair to select it"></canvas><div class="fr-sl-mapnote">Top-down, stage at the top. Click any chair, then press Seat view.</div></div>
<p class="fr-sl-out" id="sl-out"></p>
<p class="fr-sl-key"><span style="background:#3a9d5d"></span>sees every performer spot <span style="background:#d9a43a"></span>sees some <span style="background:#c8493e"></span>sees none</p>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="{{ '/assets/js/stage-sightlines.js' | relative_url }}" defer></script>
</div>

## How the model works

- **Seats.** Rows are 3 feet apart, starting 2 feet inside the tent's front edge. Chairs are 1.75 feet apart in a straight grid, with a 5 foot aisle down the middle. The room is a full house.
- **Performers.** Fifteen spots in a 5 by 3 grid across the stage, or in the gap in front of it when you pick ground level.
- **What counts as seeing.** A chair sees a performer when a straight line from the person's eyes to the top of the performer's head clears the tent's front opening and misses the heads of everyone seated in earlier rows. Seated heads are 0.8 feet wide and reach about 4.4 feet.
- **Tent.** A simple frame tent. The gable end faces the stage, so the opening rises from the eave height at the sides to the peak in the middle.

## What it does not do

This is a planning aid, not an engineering or fire-code check. It counts a performer as seen only when you can see their head, which is strict, so read it as a worst case. Real audiences stagger their seats and lean. It ignores sound, lighting, video screens, shade, and sun angle. Take the eave and peak heights from your tent supplier's quote, not from a guess, and ask your fire authority before you change a permitted tent layout.

**What it usually shows.** Flat-floor seating stays good for the first few rows. Past that, heads in front matter more than the tent does. If the back half matters, plan standing room, a raised stage, riser seating, or screens.
