/* Stage and tent sightlines: 3D planning model (three.js, served from docs/vendor/three). Units: feet.
   Axes: x = left/right, y = up, z = away from the stage front toward the audience (stage sits at negative z). */
import * as THREE from '../../vendor/three/three.module.min.js';

// The colors and light levels below were tuned without color management, so keep it off.
THREE.ColorManagement.enabled = false;

(function () {
  var $ = function (i) { return document.getElementById(i); };
  var cv = $('sl-cv'), wrap = $('sl-wrap');
  var R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true });
  R.outputColorSpace = THREE.LinearSRGBColorSpace;
  R.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  var S = new THREE.Scene();
  var cam = new THREE.PerspectiveCamera(50, 1, 0.5, 800);
  S.add(new THREE.AmbientLight(0xffffff, 0.9 * Math.PI));
  var dl = new THREE.DirectionalLight(0xffffff, 0.4 * Math.PI); dl.position.set(40, 80, 60); S.add(dl);

  var ROW_PITCH = 3, FIRST_ROW = 2, CHAIR_PITCH = 1.75, AISLE = 5, HR = 0.4, HY = 4.0, MAX_CHAIRS = 1800;
  var ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshBasicMaterial({ color: 0x8a8f98, transparent: true, opacity: 0.12, side: THREE.DoubleSide }));
  ground.rotation.x = -Math.PI / 2; S.add(ground);
  var grid = new THREE.GridHelper(320, 64, 0x888888, 0xaaaaaa); grid.material.transparent = true; grid.material.opacity = 0.25; S.add(grid);

  var stageM = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshLambertMaterial({ color: 0x6b5ca5 })); S.add(stageM);
  var tentG = new THREE.Group(); S.add(tentG);
  var dimG = new THREE.Group(); S.add(dimG);
  var perfG = new THREE.Group(); S.add(perfG);
  var perfMat = new THREE.MeshLambertMaterial({ color: 0xe9c46a });
  var perfGeo = new THREE.CylinderGeometry(0.7, 0.7, 1, 10);

  var inst = new THREE.InstancedMesh(new THREE.BoxGeometry(1.2, 1.6, 1.2), new THREE.MeshLambertMaterial({ color: 0xffffff }), MAX_CHAIRS);
  inst.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(MAX_CHAIRS * 3), 3); S.add(inst);
  var heads = new THREE.InstancedMesh(new THREE.SphereGeometry(HR, 12, 10), new THREE.MeshLambertMaterial({ color: 0x444444 }), MAX_CHAIRS); S.add(heads);
  /* Seated bodies under the heads: torso from the chair top (1.6 ft) to the shoulders (3.5 ft). Drawn only: every ray to a performer rises above shoulder height, so bodies never change who sees what. */
  var bodies = new THREE.InstancedMesh(new THREE.BoxGeometry(1.3, 1.9, 0.7), new THREE.MeshLambertMaterial({ color: 0x5f6b7a }), MAX_CHAIRS); S.add(bodies);
  var mtx = new THREE.Matrix4(), col = new THREE.Color();
  var eyeM = new THREE.Mesh(new THREE.SphereGeometry(0.7, 16, 12), new THREE.MeshBasicMaterial({ color: 0x2b6cb0 })); S.add(eyeM);
  var ray = null;
  var dimMat = new THREE.LineBasicMaterial({ color: 0x1a1a1a });

  var P = {}, chairs = [], perfs = [], rows = 1, perRow = 2, RXs = [];

  function label(txt, color) {
    var c = document.createElement('canvas'); c.width = 160; c.height = 72;
    var x = c.getContext('2d'); x.lineJoin = 'round'; x.lineWidth = 8; x.strokeStyle = 'rgba(255,255,255,0.95)';
    x.font = 'bold 44px system-ui,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.strokeText(txt, 80, 38);
    x.fillStyle = color || '#111'; x.font = 'bold 44px system-ui,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, 80, 38);
    var t = new THREE.CanvasTexture(c);
    var s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false, transparent: true }));
    s.scale.set(8.5, 3.8, 1); s.renderOrder = 10; return s;
  }
  function dim(a, b, txt, lift, dx, dz) {
    var g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(a[0], a[1], a[2]), new THREE.Vector3(b[0], b[1], b[2])]);
    var l = new THREE.Line(g, dimMat); l.renderOrder = 9; dimG.add(l);
    [a, b].forEach(function (p) {
      var tk = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(p[0] - 0.5, p[1] - 0.5, p[2]), new THREE.Vector3(p[0] + 0.5, p[1] + 0.5, p[2])]);
      dimG.add(new THREE.Line(tk, dimMat));
    });
    var s = label(txt); s.position.set((a[0] + b[0]) / 2 + (dx || 0), (a[1] + b[1]) / 2 + (lift || 0), (a[2] + b[2]) / 2 + (dz || 0)); dimG.add(s);
  }
  function clear(g) { while (g.children.length) g.remove(g.children[0]); }

  function layout() {
    rows = Math.max(1, Math.floor((P.tl - FIRST_ROW - 2) / ROW_PITCH) + 1);
    var half = P.tw / 2, xs = [], x;
    for (x = AISLE / 2; x <= half - 1.5 + 1e-6; x += CHAIR_PITCH) { xs.push(x); }
    RXs = [];
    xs.forEach(function (v) { RXs.push(v); RXs.push(-v); });
    RXs.sort(function (a, b) { return a - b; });
    perRow = RXs.length;
    chairs = [];
    for (var r = 0; r < rows; r++) RXs.forEach(function (cx) { chairs.push({ x: cx, r: r }); });
    if (chairs.length > MAX_CHAIRS) { chairs.length = MAX_CHAIRS; }
    perfs = [];
    var cols = 5, deep = 3, i, j;
    for (i = 0; i < cols; i++) for (j = 0; j < deep; j++) {
      var px = -P.sw / 2 + 2 + i * (P.sw - 4) / (cols - 1), pz, base;
      if (P.pon === 'ground') { base = 0; pz = Math.max(2, P.g * (0.2 + 0.3 * j)); }
      else { base = P.sh; pz = -2 - j * ((P.sd - 4) / (deep - 1)); }
      perfs.push({ x: px, z: pz, base: base });
    }
  }
  /* Gable end to scale (3.6 px per foot): width, eave and peak. */
  function drawGable() {
    var k = 3.6, base = 124, cx = 110, hw = P.tw / 2 * k, ev = base - P.ev * k, pk = base - P.pk * k;
    [['node-el', cx - hw, ev], ['node-pk', cx, pk]].forEach(function (n) { $(n[0]).setAttribute('cx', n[1]); $(n[0]).setAttribute('cy', n[2]); });
    [['ev-in', P.ev], ['pk-in', P.pk], ['sh-in', P.sh]].forEach(function (n) { var el = $(n[0]); if (document.activeElement !== el) el.value = n[1]; });
    var dh = P.sh * k, dw = P.sw * k; $('deck-rect').setAttribute('x', cx - dw / 2); $('deck-rect').setAttribute('width', dw); $('deck-rect').setAttribute('y', base - dh); $('deck-rect').setAttribute('height', dh);
    $('gable-poly').setAttribute('points', [[cx - hw, base], [cx - hw, ev], [cx, pk], [cx + hw, ev], [cx + hw, base]].map(function (q) { return q.join(','); }).join(' '));
  }
  /* Stage and tent rectangles share one scale (2.2 px per foot), so they compare true to size. */
  function sizeRect(el, w, d, y) { el.style.width = (w * 2.2) + 'px'; el.style.height = (d * 2.2) + 'px'; el.style.top = ((y || 0) * 2.2) + 'px'; }
  function read() {
    P = {
      g: +$('gap').value, sw: +$('sw').value, sd: +$('sd').value, sh: +$('sh').value,
      tw: +$('tw').value, tl: +$('tl').value, ev: +$('eave').value, ori: 'gable', pon: $('pon').value,
      h: 5.5, real: $('eye').value === 'real', e: $('eye').value === 'real' ? 3.75 : +$('eye').value
    };
    P.pk = Math.max(+$('peak').value, P.ev + 1);
    layout();
    var rs = $('row'), cs = $('chair');
    rs.max = rows - 1; cs.max = perRow - 1;
    if (+rs.value > rows - 1) rs.value = rows - 1;
    if (+cs.value > perRow - 1) cs.value = perRow - 1;
    P.r = +rs.value; P.ci = +cs.value;
    P.x = RXs[P.ci]; P.d = FIRST_ROW + P.r * ROW_PITCH;
    drawGable(); sizeRect($('rect-tent'), P.tw, P.tl, P.sd + P.g);
    sizeRect($('rect-stage'), P.sw, P.sd, 0);
    $('v-gap').textContent = P.g + ' ft'; $('v-sw').textContent = P.sw + ' ft'; $('v-sd').textContent = P.sd + ' ft';
    $('rl-stage').textContent = P.sw + ' × ' + P.sd + ' ft'; $('rl-tent').textContent = P.tw + ' × ' + P.tl + ' ft';
    var gl = $('rl-gap'); gl.style.top = (P.sd * 2.2) + 'px'; gl.style.height = (P.g * 2.2) + 'px'; gl.textContent = P.g >= 6 ? 'Gap ' + P.g + ' ft' : '';
    $('v-sh').textContent = P.sh + ' ft'; $('v-tw').textContent = P.tw + ' ft'; $('v-tl').textContent = P.tl + ' ft';
    $('v-ev').textContent = P.ev + ' ft'; $('v-pk').textContent = P.pk + ' ft';
    $('v-row').textContent = 'Row ' + (P.r + 1); $('v-chair').textContent = 'Chair ' + (P.ci + 1);
  }
  function openH(x) {
    var a = Math.abs(x); if (a > P.tw / 2) return -1;
    if (P.ori === 'side') return P.ev;
    return P.ev + (P.pk - P.ev) * (1 - a / (P.tw / 2));
  }
  function tentOK(vx, vy, vz, p) {
    var hy = p.base + P.h;
    if (vz <= P.g) return true;
    var t = (vz - P.g) / (vz - p.z), ix = vx + t * (p.x - vx), iy = vy + t * (hy - vy);
    return iy <= openH(ix);
  }
  /* What a person blocks: a seated head, or a standing head, shoulders and chest (spheres: height, radius). */
  var SPH_SIT = [[HY, HR]], SPH_STAND = [[5.75, 0.4], [5.0, 0.6], [4.2, 0.6]], standing = [];
  function headHit(vx, vy, vz, p, rowLimit) {
    var hy = p.base + P.h, dx = p.x - vx, dy = hy - vy, dz = p.z - vz, L2 = dx * dx + dy * dy + dz * dz;
    var wide = 0.6 * Math.sqrt(1 + (dx * dx + dy * dy) / Math.max(dz * dz, 1e-6));
    for (var rr = 0; rr < rowLimit && rr < rows; rr++) {
      var hz = P.g + FIRST_ROW + rr * ROW_PITCH; if (hz > vz || hz < p.z) continue;
      var xr = vx + (hz - vz) / dz * dx, lo = 0, hi = RXs.length;
      while (lo < hi) { var mid = (lo + hi) >> 1; if (RXs[mid] < xr - wide) lo = mid + 1; else hi = mid; }
      for (var k = lo; k < perRow && RXs[k] <= xr + wide; k++) {
        var ci = rr * perRow + k; if (ci >= chairs.length) break;
        var sp = (P.real && standing[ci]) ? SPH_STAND : SPH_SIT;
        for (var q = 0; q < sp.length; q++) {
          var px = RXs[k] - vx, py = sp[q][0] - vy, pz = hz - vz, t = (px * dx + py * dy + pz * dz) / L2; if (t < 0 || t > 1) continue;
          var qx = px - t * dx, qy = py - t * dy, qz = pz - t * dz;
          if (qx * qx + qy * qy + qz * qz < sp[q][1] * sp[q][1]) return true;
        }
      }
    }
    return false;
  }
  function sees(vx, vy, vz, p, rowLimit) { return tentOK(vx, vy, vz, p) && !(rowLimit > 0 && headHit(vx, vy, vz, p, rowLimit)); }
  function visCount(c, vy, z0) { var sz = z0 + FIRST_ROW + c.r * ROW_PITCH, n = 0; perfs.forEach(function (p) { if (sees(c.x, vy, sz, p, c.r)) n++; }); return n; }
  /* Realistic mode: front to back, a seated person who sees fewer than half the performer spots stands, if standing helps. Standing people then block the rows behind, so repeat until nobody else changes. */
  function solveStanding(z0) {
    var n = 0, i, pass, changed, half = perfs.length / 2;
    standing = []; for (i = 0; i < chairs.length; i++) standing.push(false);
    if (!P.real) return 0;
    for (pass = 0; pass < 12; pass++) {
      changed = false;
      for (i = 0; i < chairs.length; i++) {
        if (standing[i]) continue;
        var v = visCount(chairs[i], 3.75, z0);
        if (v >= half) continue;
        if (visCount(chairs[i], 5.5, z0) > v) { standing[i] = true; changed = true; n++; }
      }
      if (!changed) break;
    }
    return n;
  }

  function build() {
    clear(tentG);
    var z0 = P.g, z1 = P.g + P.tl, hw = P.tw / 2;
    var edge = new THREE.LineBasicMaterial({ color: 0xd1493f });
    function line(pts) { var g = new THREE.BufferGeometry().setFromPoints(pts.map(function (a) { return new THREE.Vector3(a[0], a[1], a[2]); })); tentG.add(new THREE.Line(g, edge)); }
    var rm = new THREE.MeshBasicMaterial({ color: 0xd1493f, transparent: true, opacity: 0.1, side: THREE.DoubleSide });
    function tri(v) { var g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); tentG.add(new THREE.Mesh(g, rm)); }
    if (P.ori === 'side') {
      var zm = z0 + P.tl / 2;
      line([[-hw, 0, z0], [-hw, P.ev, z0], [hw, P.ev, z0], [hw, 0, z0]]); line([[-hw, 0, z1], [-hw, P.ev, z1], [hw, P.ev, z1], [hw, 0, z1]]);
      line([[-hw, P.ev, z0], [-hw, P.pk, zm], [-hw, P.ev, z1]]); line([[hw, P.ev, z0], [hw, P.pk, zm], [hw, P.ev, z1]]); line([[-hw, P.pk, zm], [hw, P.pk, zm]]);
      [z0, z1].forEach(function (z) { tri([-hw, P.ev, z, hw, P.ev, z, hw, P.pk, zm, -hw, P.ev, z, hw, P.pk, zm, -hw, P.pk, zm]); });
    } else {
      [z0, z1].forEach(function (z) { line([[-hw, 0, z], [-hw, P.ev, z], [0, P.pk, z], [hw, P.ev, z], [hw, 0, z]]); });
      line([[-hw, P.ev, z0], [-hw, P.ev, z1]]); line([[hw, P.ev, z0], [hw, P.ev, z1]]); line([[0, P.pk, z0], [0, P.pk, z1]]);
      line([[-hw, 0, z0], [-hw, 0, z1]]); line([[hw, 0, z0], [hw, 0, z1]]);
      [-1, 1].forEach(function (s) { tri([s * hw, P.ev, z0, 0, P.pk, z0, 0, P.pk, z1, s * hw, P.ev, z0, 0, P.pk, z1, s * hw, P.ev, z1]); });
    }
    var all = 0, some = 0, none = 0, stood = solveStanding(z0);
    chairs.forEach(function (c, i) {
      var sz = z0 + FIRST_ROW + c.r * ROW_PITCH, vis = visCount(c, (P.real && standing[i]) ? 5.5 : P.e, z0), up = P.real && standing[i];
      if (vis === perfs.length) all++; else if (vis === 0) none++; else some++;
      mtx.makeTranslation(c.x, 0.8, sz); inst.setMatrixAt(i, mtx);
      mtx.makeTranslation(c.x, up ? 5.75 : HY, sz); heads.setMatrixAt(i, mtx);
      if (up) { mtx.makeScale(1, 3.4 / 1.9, 1); mtx.setPosition(c.x, 3.3, sz); } else mtx.makeTranslation(c.x, 2.55, sz);
      bodies.setMatrixAt(i, mtx);
      c.vis = vis; c.up = !!up;
      col.set(vis === perfs.length ? 0x3a9d5d : (vis === 0 ? 0xc8493e : 0xd9a43a)); inst.setColorAt(i, col);
    });
    inst.count = chairs.length; heads.count = chairs.length; bodies.count = chairs.length;
    inst.instanceMatrix.needsUpdate = true; inst.instanceColor.needsUpdate = true; heads.instanceMatrix.needsUpdate = true; bodies.instanceMatrix.needsUpdate = true;
    drawMap();
    return { all: all, some: some, none: none, n: chairs.length, stood: stood };
  }

  /* Top-down seat map: stage at the top, same left/right as the audience looking at the stage. Click a chair to pick it. */
  var mapCv = $('sl-map'), mapCtx = mapCv.getContext('2d'), mapG = null;
  function drawMap() {
    var w = Math.min(mapCv.parentNode.clientWidth || 340, 420), rowH = 13, top = 20, h = top + rows * rowH + 6, dpr = window.devicePixelRatio || 1;
    mapCv.style.width = w + 'px'; mapCv.style.height = h + 'px'; mapCv.width = w * dpr; mapCv.height = h * dpr;
    var k = w / P.tw, cw = Math.max(3, CHAIR_PITCH * k - 1.5), sel = [+$('row').value, +$('chair').value];
    mapG = { k: k, w: w, rowH: rowH, top: top, cw: cw };
    mapCtx.setTransform(dpr, 0, 0, dpr, 0, 0); mapCtx.clearRect(0, 0, w, h);
    mapCtx.fillStyle = '#7a63c9'; mapCtx.fillRect(w / 2 - Math.min(P.sw, P.tw) * k / 2, 2, Math.min(P.sw, P.tw) * k, 12);
    mapCtx.fillStyle = '#fff'; mapCtx.font = '600 9px sans-serif'; mapCtx.textAlign = 'center'; mapCtx.fillText('STAGE', w / 2, 11);
    chairs.forEach(function (c, i) {
      var x = w / 2 + c.x * k - cw / 2, y = top + c.r * rowH, picked = c.r === sel[0] && (i % perRow) === sel[1];
      mapCtx.fillStyle = c.vis === perfs.length ? '#3a9d5d' : (c.vis === 0 ? '#c8493e' : '#d9a43a');
      mapCtx.fillRect(x, y, cw, rowH - 3);
      if (c.up) { mapCtx.fillStyle = '#fff'; mapCtx.beginPath(); mapCtx.arc(x + cw / 2, y + (rowH - 3) / 2, Math.max(1.2, Math.min(cw, rowH - 3) * 0.22), 0, 6.283); mapCtx.fill(); }
      if (picked) { mapCtx.strokeStyle = '#111'; mapCtx.lineWidth = 2; mapCtx.strokeRect(x - 1, y - 1, cw + 2, rowH - 1); }
    });
  }
  mapCv.addEventListener('click', function (e) {
    if (!mapG) return;
    var r = mapCv.getBoundingClientRect(), x = (e.clientX - r.left - mapG.w / 2) / mapG.k, row = Math.floor((e.clientY - r.top - mapG.top) / mapG.rowH);
    row = Math.max(0, Math.min(rows - 1, row));
    var best = 0, bd = 1e9; RXs.forEach(function (v, i) { var d = Math.abs(v - x); if (d < bd) { bd = d; best = i; } });
    $('row').value = row; $('chair').value = best; update();
  });
  var dimBack = false; /* camera is behind the stage */
  var dimSide = -1; /* which side (x sign) the camera is on; dimension numbers sit on that outer side */
  function buildDims() {
    clear(dimG);
    var z0 = P.g, z1 = P.g + P.tl, hw = P.tw / 2, sx = P.sw / 2, m = dimSide, wide = Math.max(hw, sx);
    /* beyond C and D, the back edge: raised and farther out in rear views (clears the deck), close to the stage on the ground in front views */
    var swz = dimBack ? -P.sd - 2.5 : -P.sd - 7, swy = dimBack ? 0.3 : P.sh + 0.3;
    dim([-sx, swy, swz], [sx, swy, swz], P.sw + "'", 1.8);
    dim([m * (wide + 1.5), 0.3, 0], [m * (wide + 1.5), 0.3, -P.sd], P.sd + "'", 1.8, m * 5);
    var dm = dimBack ? -m : m; /* rear views: camera side; front views: the opposite back corner */
    if (P.sh > 0) dim([dm * (sx + 1.5), 0, -P.sd], [dm * (sx + 1.5), P.sh, -P.sd], P.sh + "'", 0);
    if (P.g > 0) dim([m * (wide + 1.5), 0.3, 0], [m * (wide + 1.5), 0.3, z0], P.g + "'", 1.8, m * 5);
    dim([m * (wide + 1.5), 0.3, z0], [m * (wide + 1.5), 0.3, z1], P.tl + "'", 1.8, m * 5);
    var twz = dimBack ? z0 - 1.5 : z1 + 1.5, out = dimBack ? -4 : 4; /* labels move outward from the line, the line stays put */ /* rear views: beyond G and H; front views: between E and F */
    dim([-hw, 0.3, twz], [hw, 0.3, twz], P.tw + "'", 1.8, 0, out);
    /* Height lines stand just outside the tent end that the width label is on, so no number sits over seats. */
    var ez = twz;
    /* eave pole: always at the tent's rear end; Rear left G, Rear right H, Front left H, Front right G */
    var exx = (dimBack ? m : -m) * hw, ezz = z1 + 1.5;
    dim([exx, 0, ezz], [exx, P.ev, ezz], P.ev + "'", 0, 0, 4);
    dim([0, 0, z1 + 1.5], [0, P.pk, z1 + 1.5], P.pk + "'", 0); /* peak: between G and H in every view */
  }
  function buildPerfs() {
    clear(perfG);
    stageM.scale.set(P.sw, Math.max(P.sh, 0.05), P.sd); stageM.position.set(0, Math.max(P.sh, 0.05) / 2, -P.sd / 2);
    perfs.forEach(function (p) {
      var m = new THREE.Mesh(perfGeo, perfMat); m.scale.y = P.h; m.position.set(p.x, p.base + P.h / 2, p.z); perfG.add(m);
    });
  }

  var curView = 'orbit', az = -0.65, el = 0.42, dist = 105, tgt = new THREE.Vector3(0, 4, 28), pan = new THREE.Vector3(), dragPan = false, lyaw = 0, lpitch = 0.12;
  function update() {
    read(); var st = build(); buildDims(); buildPerfs();
    
    var vx = P.x, vy = (P.real && standing[P.r * perRow + P.ci]) ? 5.5 : P.e, vz = P.g + P.d; P.eyeNow = vy; eyeM.position.set(vx, vy, vz);
    if (ray) S.remove(ray);
    var seen = 0; perfs.forEach(function (p) { if (sees(vx, vy, vz, p, P.r)) seen++; });
    var fc = perfs[Math.floor(perfs.length / 2)];
    var ok = sees(vx, vy, vz, fc, P.r);
    var g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(vx, vy, vz), new THREE.Vector3(fc.x, fc.base + P.h, fc.z)]);
    ray = new THREE.Line(g, new THREE.LineBasicMaterial({ color: ok ? 0x3a9d5d : 0xc8493e })); S.add(ray);
    tgt.set(0, 4, P.g + P.tl / 2 - 6);
    $('k-n').textContent = st.n; $('k-all').textContent = st.all; $('k-some').textContent = st.some; $('k-none').textContent = st.none;
    $('sl-out').textContent = 'Sees ' + seen + ' of ' + perfs.length + ' performer spots';
    var sg = $('sl-stand'); if (sg) { sg.hidden = !P.real; sg.textContent = st.stood + ' of ' + st.n + ' people stand up' + (standing[P.r * perRow + P.ci] ? ' (including you)' : ''); }
    view(curView);
  }
  function view(v) {
    curView = v;
    [].forEach.call(document.querySelectorAll('#sl-views button'), function (b) { b.classList.toggle('on', !b.dataset.az && b.dataset.v === v); });
    var seat = v === 'seat'; eyeM.visible = !seat; dimG.visible = !seat; if (ray) ray.visible = !seat;
    cam.fov = seat ? 70 : 50; cam.near = seat ? 0.1 : 0.5; cam.updateProjectionMatrix();
    var mid = P.g / 2 + P.tl / 2 - P.sd / 2;
    if (v === 'top') { cam.position.set(pan.x, 90 + P.tl * 1.4 + pan.y, mid + pan.z); cam.up.set(0, 0, -1); cam.lookAt(pan.x, pan.y, mid + pan.z); }
    else if (v === 'side') { cam.up.set(0, 1, 0); cam.position.set(80 + P.tl * 1.2, 14, mid); cam.lookAt(0, 8, mid); }
    else if (seat) { cam.up.set(0, 1, 0); var ey = P.eyeNow || P.e; cam.position.set(P.x, ey, P.g + P.d); var tx = P.x + Math.sin(lyaw) * 50, tz = P.g + P.d - Math.cos(lyaw) * 50; cam.lookAt(tx, ey + Math.tan(lpitch) * 50, tz); }
    else { cam.up.set(0, 1, 0); var T = tgt.clone().add(pan); cam.position.set(T.x + dist * Math.cos(el) * Math.sin(az), T.y + dist * Math.sin(el), T.z + dist * Math.cos(el) * Math.cos(az)); cam.lookAt(T); }
    if (!seat) { var ns = Math.abs(cam.position.x) > 1 ? (cam.position.x >= 0 ? 1 : -1) : dimSide, nb = cam.position.z < 0; if (ns !== dimSide || nb !== dimBack) { dimSide = ns; dimBack = nb; buildDims(); } }
  }
  [].forEach.call(document.querySelectorAll('#sl-views button'), function (b) {
    b.addEventListener('click', function () {
      if (b.dataset.v === 'seat') { lyaw = -Math.atan2(0 - P.x, P.g + P.d + 12); lpitch = 0.12; }
      if (b.dataset.az) { az = +b.dataset.az; el = 0.42; dist = 135; }
      if (b.dataset.v !== 'seat') pan.set(0, 0, 0);
      view(b.dataset.v);
      document.querySelectorAll('#sl-views button').forEach(function (o) { o.classList.toggle('on', o === b); });
    });
  });
  function wireToggle(tgId, valId) {
    var tg = $(tgId);
    tg.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      $(valId).value = b.getAttribute('data-v');
      [].forEach.call(tg.children, function (x) { var on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); });
      update();
    });
  }
  wireToggle('eye-tg', 'eye'); wireToggle('pon-tg', 'pon');

  /* Drag the round corner handles on the overhead diagram to resize the stage and tent (replaces the sliders; the hidden range inputs still hold the values). */
  (function () {
    var box = $('planbox'), K = 2.2;
    function set(id, v) { var el = $(id); el.value = v; }
    document.querySelectorAll('.fr-sl-h, .fr-sl-mv').forEach(function (h) {
      h.addEventListener('pointerdown', function (e) {
        e.preventDefault(); h.setPointerCapture(e.pointerId);
        var kind = h.getAttribute('data-h'), y0 = e.clientY, g0 = +$('gap').value;
        function move(ev) {
          var r = box.getBoundingClientRect(), x = (ev.clientX - (r.left + r.width / 2)) / K, y = (ev.clientY - r.top) / K;
          var wv = Math.max(0, x) * 2, sd = +$('sd').value, g = +$('gap').value, maxFt = (r.height - 2) / K;
          if (kind === 'stage-br') {
            set('sw', Math.round(wv / 2) * 2); sd = Math.round(y / 2) * 2; set('sd', sd);
            var sdv = +$('sd').value; var room = maxFt - sdv - (+$('gap').value) - (+$('tl').value);
            if (room < 0) set('gap', Math.max(0, +$('gap').value + room));
          } else if (kind === 'tent-move') {
            var gm = Math.round(g0 + (ev.clientY - y0) / K); set('gap', Math.min(gm, Math.floor(maxFt - sd - (+$('tl').value))));
          } else {
            set('tw', Math.round(wv / 2) * 2); set('tl', Math.min(Math.round((y - sd - g) / 2) * 2, Math.floor((maxFt - sd - g) / 2) * 2));
          }
          update();
        }
        function up() { h.removeEventListener('pointermove', move); h.removeEventListener('pointerup', up); h.removeEventListener('pointercancel', up); }
        h.addEventListener('pointermove', move); h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up);
      });
    });
  })();

  /* Drag the round nodes on the gable drawing to set eave and peak height. */
  (function () {
    var svg = $('gable-svg'); svg.style.touchAction = 'none';
    svg.querySelectorAll('.fr-sl-node').forEach(function (n) {
      n.addEventListener('pointerdown', function (e) {
        e.preventDefault(); n.setPointerCapture(e.pointerId);
        var which = n.getAttribute('data-n');
        function move(ev) {
          var pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
          var q = pt.matrixTransform(svg.getScreenCTM().inverse()), ft = (124 - q.y) / 3.6;
          $(which === 'eave' ? 'eave' : which === 'deck' ? 'sh' : 'peak').value = Math.round(ft * 2) / 2; update();
        }
        function up() { n.removeEventListener('pointermove', move); n.removeEventListener('pointerup', up); n.removeEventListener('pointercancel', up); }
        n.addEventListener('pointermove', move); n.addEventListener('pointerup', up); n.addEventListener('pointercancel', up);
      });
    });
  })();
  /* Eave, peak and deck number boxes on the gable diagram. */
  [['ev-in', 'eave', 7, 12], ['pk-in', 'peak', 10, 24], ['sh-in', 'sh', 0, 4]].forEach(function (c) {
    var di = $(c[0]), tg = $(c[1]);
    di.addEventListener('input', function () { if (di.value === '' || isNaN(+di.value)) return; tg.value = Math.max(c[2], Math.min(c[3], Math.round(+di.value * 2) / 2)); update(); });
    di.addEventListener('blur', function () { update(); di.value = tg.value; });
  });
  ['gap', 'sw', 'sd', 'sh', 'tw', 'tl', 'eave', 'peak'].forEach(function (i) { $(i).addEventListener('input', update); });
  var drag = null;
  cv.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  cv.addEventListener('pointerdown', function (e) { drag = [e.clientX, e.clientY]; dragPan = e.shiftKey || e.button === 2; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointerup', function () { drag = null; });
  cv.addEventListener('pointermove', function (e) {
    if (!drag) return; var dx = e.clientX - drag[0], dy = e.clientY - drag[1]; drag = [e.clientX, e.clientY];
    if (dragPan && curView !== 'seat') {
      /* Shift-drag or right-drag: slide the view along the screen's own left/right and up/down. */
      cam.updateMatrix(); var rt = new THREE.Vector3().setFromMatrixColumn(cam.matrix, 0), up = new THREE.Vector3().setFromMatrixColumn(cam.matrix, 1);
      var k = 2 * cam.position.distanceTo(tgt.clone().add(pan)) * Math.tan(cam.fov * Math.PI / 360) / Math.max(1, wrap.clientHeight);
      pan.addScaledVector(rt, -dx * k).addScaledVector(up, dy * k); view(curView); return;
    }
    if (curView === 'seat') { lyaw = Math.max(-1.3, Math.min(1.3, lyaw + dx * 0.004)); lpitch = Math.max(-0.3, Math.min(0.6, lpitch - dy * 0.004)); view('seat'); }
    else { az -= dx * 0.006; el = Math.max(0.05, Math.min(1.5, el + dy * 0.006)); view('orbit'); }
  });
  cv.addEventListener('wheel', function (e) { e.preventDefault(); if (curView === 'seat') return; dist = Math.max(30, Math.min(400, dist * (1 + e.deltaY * 0.001))); view('orbit'); }, { passive: false });
  function size() { var w = wrap.clientWidth, h = wrap.clientHeight; R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
  window.addEventListener('resize', size); size(); update();
  (function loop() { R.render(S, cam); requestAnimationFrame(loop); })();
})();
