---
title: Stage and tent sightlines
layout: default
crumb_parent: Toolkit
crumb_parent_url: /toolkit
image: /assets/images/og-stage-sightlines.png
---

<div class="fr-sl" markdown="0">
<div id="sl-wrap"><canvas id="sl-cv"></canvas>
<div class="fr-sl-views" id="sl-views" role="group" aria-label="View">
  <button type="button" data-v="orbit" class="on" title="Orbit view" aria-label="Orbit view"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 4 7.5v9L12 21l8-4.5v-9L12 3Z"/><path d="M4 7.5 12 12l8-4.5M12 12v9"/></svg></button>
  <button type="button" data-v="top" title="Top view" aria-label="Top view"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 9h16M12 9v11"/></svg></button>
  <button type="button" data-v="seat" title="Seat view (eye level)" aria-label="Seat view (eye level)"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg></button>
</div>
<div class="fr-sl-opts">
    <div class="fr-sl-field">Performers on <input type="hidden" id="pon" value="stage"><span class="fr-sl-toggle" id="pon-tg" role="group" aria-label="Performers on"><button type="button" class="on fr-sl-ico" data-v="stage" aria-pressed="true" title="Performers on the stage" aria-label="Performers on the stage"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="15" width="18" height="5" rx="1"/><circle cx="12" cy="4.5" r="2"/><path d="M12 7.5v4M12 11.5l-2 3.5M12 11.5l2 3.5M9 9.5l3-1.5 3 1.5"/></svg></button><button type="button" class="fr-sl-ico" data-v="ground" aria-pressed="false" title="Performers on the ground" aria-label="Performers on the ground"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 20h18"/><circle cx="12" cy="8.5" r="2"/><path d="M12 11.5v4M12 15.5l-2 4.5M12 15.5l2 4.5M9 13.5l3-1.5 3 1.5"/></svg></button></span></div>
    <div class="fr-sl-field">Eye height <input type="hidden" id="eye" value="real"><span class="fr-sl-toggle" id="eye-tg" role="group" aria-label="Eye height"><button type="button" class="fr-sl-ico" data-v="3.75" aria-pressed="false" title="Sitting" aria-label="Sitting"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="5" r="2"/><path d="M9 8v6h6l2 6M9 14l-1 6M7 11h4"/></svg></button><button type="button" class="fr-sl-ico" data-v="5.5" aria-pressed="false" title="Standing" aria-label="Standing"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="4.5" r="2"/><path d="M12 8v7M12 15l-2.5 6M12 15l2.5 6M8 11l4-3 4 3"/></svg></button><button type="button" class="on fr-sl-ico" data-v="real" aria-pressed="true" title="Realistic: people stand when they cannot see" aria-label="Realistic: people stand when they cannot see"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="7" cy="9" r="1.8"/><path d="M7 11.5v4h3.5l1.5 4M7 15.5l-1 4"/><circle cx="17" cy="4.5" r="1.8"/><path d="M17 7.5v6M17 13.5l-2 5.5M17 13.5l2 5.5M14 10l3-2.5 3 2.5"/></svg></button></span></div>
</div>
</div>
<div class="fr-sl-pads">
<div class="fr-sl-c fr-sl-c-plan">
  <div class="fr-sl-pad fr-sl-plan">
    <div class="fr-sl-padbox fr-sl-planbox" id="planbox" aria-label="Stage and tent from above. Drag the round handles on the corners to resize.">
      <div class="fr-sl-rect fr-sl-rect-stage" id="rect-stage"><b class="fr-sl-rl" id="rl-stage"></b><i class="fr-sl-h" data-h="stage-br" title="Drag to resize the stage"></i></div>
      <div class="fr-sl-gaplab" id="rl-gap"></div>
      <div class="fr-sl-rect fr-sl-rect-tent" id="rect-tent"><b class="fr-sl-rl" id="rl-tent"></b><i class="fr-sl-mv" data-h="tent-move" title="Drag to move the tent toward or away from the stage" aria-label="Move tent"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v18M3 12h18M12 3l-3 3M12 3l3 3M12 21l-3-3M12 21l3-3M3 12l3-3M3 12l3 3M21 12l-3-3M21 12l-3 3"/></svg></i><i class="fr-sl-h fr-sl-h-br" data-h="tent-br" title="Drag to set the tent length and width"></i></div>
    </div>
    <div hidden>
      <input id="sw" type="range" min="16" max="60" step="2" value="32"><b id="v-sw"></b>
      <input id="sd" type="range" min="12" max="40" step="2" value="24"><b id="v-sd"></b>
      <input id="gap" type="range" min="0" max="40" step="1" value="20"><b id="v-gap"></b>
      <input id="tl" type="range" min="20" max="120" step="2" value="60"><b id="v-tl"></b>
      <input id="eave" type="range" min="7" max="12" step="0.5" value="8"><b id="v-ev"></b>
      <input id="peak" type="range" min="10" max="24" step="0.5" value="13"><b id="v-pk"></b>
      <input id="sh" type="range" min="0" max="4" step="0.5" value="4"><b id="v-sh"></b>
      <input id="tw" type="range" min="20" max="60" step="2" value="40"><b id="v-tw"></b>
    </div>
  </div>
</div>
<div class="fr-sl-c fr-sl-c-map">
<input type="hidden" id="row" value="9"><input type="hidden" id="chair" value="13">
<div class="fr-sl-mapwrap"><div class="fr-sl-maphead">Pick your seat: <b id="v-row"></b>, <b id="v-chair"></b></div><p class="fr-sl-out" id="sl-out"></p><p class="fr-sl-out" id="sl-stand" hidden></p><canvas id="sl-map" class="fr-sl-map" aria-label="Seat map: click a chair to select it"></canvas></div>
<p class="fr-sl-key"><span class="fr-sl-keyhead">All <b id="k-n"></b> chairs</span><span class="fr-sl-k"><i style="background:#3a9d5d"></i>Sees every performer spot<b id="k-all"></b></span><span class="fr-sl-k"><i style="background:#d9a43a"></i>Sees some<b id="k-some"></b></span><span class="fr-sl-k"><i style="background:#c8493e"></i>Sees none<b id="k-none"></b></span></p>
</div>
<div class="fr-sl-c fr-sl-c-gable">
  <div class="fr-sl-pad">
    <div class="fr-sl-gstack">
      <div class="fr-sl-padbox"><svg id="gable-svg" viewBox="-24 0 268 130" preserveAspectRatio="xMidYMax meet" aria-label="Tent gable end to scale"><line x1="-24" y1="124" x2="244" y2="124" stroke="#b9b2a4"/><polygon id="gable-poly" fill="rgba(192,57,43,.15)" stroke="#c0392b" stroke-width="2" points=""/><rect id="deck-rect" x="55" y="124" width="110" height="0" fill="#7a63c7" fill-opacity=".9" stroke="#5b46a8" stroke-width="1.5"/><circle class="fr-sl-node" id="node-el" data-n="eave" r="6" cx="0" cy="0"><title>Drag to set the eave height</title></circle><circle class="fr-sl-node" id="node-pk" data-n="peak" r="6" cx="0" cy="0"><title>Drag to set the peak height</title></circle></svg><label class="fr-sl-gd fr-sl-ge" id="gt-ev">Eave <span class="fr-sl-nb"><input type="number" id="ev-in" min="7" max="12" step="0.5" value="8" inputmode="decimal" aria-label="Eave height in feet"><i>ft</i></span></label><label class="fr-sl-gd fr-sl-gp" id="gt-pk">Peak <span class="fr-sl-nb"><input type="number" id="pk-in" min="10" max="24" step="0.5" value="13" inputmode="decimal" aria-label="Peak height in feet"><i>ft</i></span></label><label class="fr-sl-gd" id="gt-sh">Deck <span class="fr-sl-nb"><input type="number" id="sh-in" min="0" max="4" step="0.5" value="4" inputmode="decimal" aria-label="Stage deck height in feet"><i>ft</i></span></label></div>
    </div>
    <p class="fr-sl-howto"><b>How to use it.</b> Drag to rotate the view, scroll to zoom, and Shift-drag (or right-drag) to slide it. The Orbit button re-centers it. Click a chair on the seat map, then press the eye icon at the lower left of the 3D view to stand in that chair at eye level and look at the stage. Switch <em>Performers on</em> to <b>Ground</b> to test lion dance and anything else that happens at floor level. Drag the round handles on the two diagrams to resize the stage and tent.</p>
  </div>
</div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="{{ '/assets/js/stage-sightlines.js' | relative_url }}" defer></script>
</div>
