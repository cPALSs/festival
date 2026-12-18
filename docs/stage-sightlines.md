---
title: Stage and tent sightlines
layout: default
crumb_parent: Toolkit
crumb_parent_url: /toolkit
---

**How to use it.** Drag to rotate the view. Click a chair on the seat map, then press **Seat view** to stand in that chair at eye level and look at the stage. Switch *Performers on* to **ground in front of the stage** to test lion dance and anything else that happens at floor level.

<div class="fr-sl" markdown="0">
<div id="sl-wrap"><canvas id="sl-cv"></canvas></div>
<div class="fr-sl-views" id="sl-views">
  <button type="button" data-v="orbit" class="on">Orbit</button><button type="button" data-v="top">Top</button><button type="button" data-v="seat">Seat view (eye level)</button>
</div>
<div class="fr-sl-pads">
<div class="fr-sl-c fr-sl-c-stage">
  <div class="fr-sl-pad fr-sl-pad-stagebox"><div class="fr-sl-padtitle">Stage</div>
    <label class="fr-sl-padw fr-sl-padw-stage">Width <b id="v-sw"></b><input id="sw" type="range" min="16" max="60" step="2" value="32"></label>
    <div class="fr-sl-padbody"><div class="fr-sl-padbox"><div class="fr-sl-rect fr-sl-rect-stage" id="rect-stage"></div></div>
    <label class="fr-sl-padd">Depth <b id="v-sd"></b><input id="sd" type="range" min="12" max="40" step="2" value="24" orient="vertical"></label></div></div>
</div>
<div class="fr-sl-c fr-sl-c-deck">
  <div class="fr-sl-pad"><div class="fr-sl-padtitle">&nbsp;</div>
    <label class="fr-sl-padw"><span>Stage deck height</span> <b id="v-sh"></b><input id="sh" type="range" min="0" max="8" step="0.5" value="4"></label>
    <div class="fr-sl-field">Performers on <input type="hidden" id="pon" value="stage"><span class="fr-sl-toggle" id="pon-tg" role="group" aria-label="Performers on"><button type="button" class="on" data-v="stage" aria-pressed="true">Stage</button><button type="button" data-v="ground" aria-pressed="false">Ground</button></span></div></div>
</div>
<div class="fr-sl-c fr-sl-c-map">
<input type="hidden" id="row" value="9"><input type="hidden" id="chair" value="13">
<div class="fr-sl-mapwrap"><div class="fr-sl-maphead">Pick your seat: <b id="v-row"></b>, <b id="v-chair"></b></div><canvas id="sl-map" class="fr-sl-map" aria-label="Seat map: click a chair to select it"></canvas><div class="fr-sl-mapnote">Top-down, stage at the top. Click any chair, then press Seat view.</div></div>
</div>
<div class="fr-sl-c fr-sl-c-gap">
  <label class="fr-sl-gap fr-sl-padw-stage">Gap, stage to tent <b id="v-gap"></b><input id="gap" type="range" min="0" max="40" step="1" value="20"></label>
</div>
<div class="fr-sl-c fr-sl-c-tent">
  <div class="fr-sl-pad fr-sl-pad-tentbox"><div class="fr-sl-padtitle">Tent</div>
    <label class="fr-sl-padw fr-sl-padw-stage">Width <b id="v-tw"></b><input id="tw" type="range" min="20" max="60" step="2" value="40"></label>
    <div class="fr-sl-padbody"><div class="fr-sl-padbox"><div class="fr-sl-rect fr-sl-rect-tent" id="rect-tent"></div></div>
    <label class="fr-sl-padd">Length <b id="v-tl"></b><input id="tl" type="range" min="20" max="100" step="2" value="60" orient="vertical"></label></div></div>
</div>
<div class="fr-sl-c fr-sl-c-gable">
  <div class="fr-sl-pad"><div class="fr-sl-padtitle">Tent gable end</div>
    <div class="fr-sl-padbody fr-sl-gablebody">
      <label class="fr-sl-padd">Eave <b id="v-ev"></b><input id="eave" type="range" min="7" max="12" step="0.5" value="8"></label>
      <div class="fr-sl-padbox"><svg id="gable-svg" viewBox="0 0 220 130" preserveAspectRatio="xMidYMax meet" aria-label="Tent gable end to scale"><line x1="0" y1="124" x2="220" y2="124" stroke="#b9b2a4"/><polygon id="gable-poly" fill="rgba(192,57,43,.15)" stroke="#c0392b" stroke-width="2" points=""/></svg></div>
      <label class="fr-sl-padd">Peak <b id="v-pk"></b><input id="peak" type="range" min="10" max="24" step="0.5" value="13"></label>
    </div></div>
  <div class="fr-sl-field">Eye height <input type="hidden" id="eye" value="3.75"><span class="fr-sl-toggle" id="eye-tg" role="group" aria-label="Eye height"><button type="button" class="on" data-v="3.75" aria-pressed="true">Sitting</button><button type="button" data-v="5.5" aria-pressed="false">Standing</button></span></div>
</div>
</div>
<p class="fr-sl-out" id="sl-out"></p>
<p class="fr-sl-key"><span style="background:#3a9d5d"></span>sees every performer spot <span style="background:#d9a43a"></span>sees some <span style="background:#c8493e"></span>sees none</p>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="{{ '/assets/js/stage-sightlines.js' | relative_url }}" defer></script>
</div>
