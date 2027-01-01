// ---------- PENGHUNI: orang beraktivitas lalu-lalang (A* di grid 10 cm) + cek jalur ----------
const PPL = (() => {
  const CELL = 100, X0 = 0, Y0 = -600, NX = 71, NY = 147, PR = 200;   // radius badan 20 cm → butuh celah 40 cm
  const idx = (i, j) => j * NX + i, cx = i => X0 + (i + .5) * CELL, cy = j => Y0 + (j + .5) * CELL;
  const blocked = new Uint8Array(NX * NY);
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const x = cx(i), y = cy(j); if (x < 160 || x > 6840 || y > 13840 || y < -500) blocked[idx(i, j)] = 1; }
  for (const c of COL) {   // kotak tabrakan (dinding, perabot, pagar, kolam, pohon)
    if (c[5] < 350) continue;
    const i0 = Math.max(0, Math.floor((c[0] - PR - X0) / CELL)), i1 = Math.min(NX - 1, Math.floor((c[2] + PR - X0) / CELL));
    const j0 = Math.max(0, Math.floor((c[1] - PR - Y0) / CELL)), j1 = Math.min(NY - 1, Math.floor((c[3] + PR - Y0) / CELL));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = cx(i), y = cy(j);
      const dx = Math.max(c[0] - x, 0, x - c[2]), dy = Math.max(c[1] - y, 0, y - c[3]); if (dx * dx + dy * dy < PR * PR) blocked[idx(i, j)] = 1; }
  }
  const cellOf = (x, y) => [Math.max(0, Math.min(NX - 1, Math.floor((x - X0) / CELL))), Math.max(0, Math.min(NY - 1, Math.floor((y - Y0) / CELL)))];
  const free = (x, y) => { const [i, j] = cellOf(x, y); return !blocked[idx(i, j)]; };
  function nearestFree(x, y, maxR = 6) { const [i, j] = cellOf(x, y); if (!blocked[idx(i, j)]) return [i, j];
    for (let r = 1; r <= maxR; r++) for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) { if (Math.max(Math.abs(di), Math.abs(dj)) !== r) continue;
      const a = i + di, b = j + dj; if (a >= 0 && b >= 0 && a < NX && b < NY && !blocked[idx(a, b)]) return [a, b]; } return null; }
  // jangkauan dari gerbang (flood fill) → untuk laporan
  const reach = new Uint8Array(NX * NY); { const s = nearestFree(4600, 700); const q = [idx(...s)]; reach[q[0]] = 1;
    while (q.length) { const k = q.pop(), i = k % NX, j = (k / NX) | 0; for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const a = i + di, b = j + dj;
      if (a < 0 || b < 0 || a >= NX || b >= NY) continue; const n = idx(a, b); if (!blocked[n] && !reach[n]) { reach[n] = 1; q.push(n); } } } }
  function astar(sx, sy, tx, ty) {
    const s = nearestFree(sx, sy), g = nearestFree(tx, ty); if (!s || !g) return null;
    const S = idx(...s), G = idx(...g); if (!reach[S] || !reach[G]) return null;
    const gS = new Float32Array(NX * NY).fill(1e9), came = new Int32Array(NX * NY).fill(-1), open = [S], inO = new Uint8Array(NX * NY); gS[S] = 0; inO[S] = 1;
    const h = k => Math.hypot(k % NX - g[0], ((k / NX) | 0) - g[1]);
    const f = new Float32Array(NX * NY).fill(1e9); f[S] = h(S);
    while (open.length) { let bi = 0; for (let k = 1; k < open.length; k++) if (f[open[k]] < f[open[bi]]) bi = k; const cur = open[bi]; open[bi] = open[open.length - 1]; open.pop(); inO[cur] = 0;
      if (cur === G) break; const i = cur % NX, j = (cur / NX) | 0;
      for (const [di, dj, w] of [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]]) {
        const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= NX || b >= NY) continue; const n = idx(a, b); if (blocked[n]) continue;
        if (di && dj && (blocked[idx(i + di, j)] || blocked[idx(i, j + dj)])) continue;
        const ng = gS[cur] + w; if (ng < gS[n]) { gS[n] = ng; came[n] = cur; f[n] = ng + h(n); if (!inO[n]) { inO[n] = 1; open.push(n); } } } }
    if (came[G] < 0 && G !== S) return null;
    const pts = []; for (let k = G; k !== -1; k = came[k]) pts.push([cx(k % NX), cy((k / NX) | 0)]); pts.reverse();
    // tarik tali: buang titik yang masih bisa dilihat langsung
    const los = (a, b) => { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 40); for (let k = 1; k < n; k++) { if (!free(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)) return false; } return true; };
    const out = [pts[0]]; let k = 0; while (k < pts.length - 1) { let m = pts.length - 1; while (m > k + 1 && !los(pts[k], pts[m])) m--; out.push(pts[m]); k = m; }
    return out;
  }
  // titik aktivitas dari perabot & ruang
  const FV = { s: [0, -1], n: [0, 1], e: [1, 0], w: [-1, 0] }, room = id => D.rooms.find(r => r.id === id);
  const POI = [];
  const add = (name, x, y, face, act, who, seat) => POI.push({ name, x, y, face, act, who, seat });
  for (const f of D.furn) { const [fx, fy] = FV[f.face || 's'], c = [f.x + f.w / 2, f.y + f.d / 2], half = (fy ? f.d : f.w) / 2;
    const front = k => [c[0] + fx * (half + k), c[1] + fy * (half + k)], look = Math.atan2(-fx, -fy);
    const L = f.label || f.k;
    if (f.k === 'fridge') add('ambil minum di kulkas', ...front(330), look, 'stand', 'kel');
    if (f.k === 'counter' && /dapur/.test(L)) add('memasak', ...front(330), look, 'cook', 'kel');
    if (f.k === 'washer') add('mencuci baju', ...front(330), look, 'stand', 'kel');
    if (f.k === 'desk') add('belajar', ...front(330), look, 'stand', 'kel');
    if (f.k === 'wardrobe') add('ambil baju', ...front(330), look, 'stand', 'kel');
    if (f.k === 'sink' || f.k === 'toilet') { const r = D.rooms.find(r => c[0] > r.b[0] && c[0] < r.b[2] && c[1] > r.b[1] && c[1] < r.b[3]);
      add(r && r.id === 'wctamu' ? 'ke WC tamu' : 'ke kamar mandi', ...front(300), look, 'stand', r && r.id === 'wctamu' ? 'tamu' : 'kel'); }
    if (f.k === 'sofa') { const app = front(380), seat = [c[0] + fx * half * .15, c[1] + fy * half * .15];
      const inTamu = room('tamu') && c[0] < room('tamu').b[2] && c[1] < room('tamu').b[3] && c[1] > room('tamu').b[1];
      add('duduk di sofa', ...app, Math.atan2(fx, fy), 'sit', D.id === 't60' && inTamu ? 'tamu' : 'kel', seat); }
    if (f.k === 'bed') { const sx = f.x + f.w + 330, sy = f.y + f.d / 2; add('istirahat di kamar', sx, sy, -Math.PI / 2, 'stand', 'kel'); }
  }
  const tm = room('taman'); if (tm) add('bersantai di taman', (tm.b[0] + tm.b[2]) / 2 + 300, tm.b[3] - 500, Math.PI, 'stand', 'kel');
  add('di teras', 5600, 2000, 0, 'stand', 'semua');
  if (room('servis')) add('menjemur', 3300, room('servis').b[1] + 700, 0, 'stand', 'kel');
  // laporan cek jalur
  const report = POI.map(p => { const c = nearestFree(p.x, p.y, 3); return { p, ok: !!(c && reach[idx(...c)]) }; });
  const bad = report.filter(r => !r.ok);
  // ---- model orang (low-poly, berkaus warna) ----
  const SKIN = ['#c68c5a', '#a86f44', '#e0b088', '#8d5a3b'], SHIRT = ['#2f7d3b', '#c0392b', '#2e6bb0', '#e0a21b', '#7d4aa8', '#1d1d1b'];
  function person(i, kid, guest) {
    const g = new THREE.Group(), h = kid ? .72 : 1, sm = mk({ color: SKIN[i % 4], roughness: .7 }), cm = mk({ color: guest ? '#6b655b' : SHIRT[i % 6], roughness: .8 }), pm = mk({ color: '#2b3442', roughness: .85 });
    const part = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; return o; };
    const hip = new THREE.Group(); hip.position.y = .9 * h; g.add(hip);
    const torso = part(new THREE.CapsuleGeometry(.15 * h, .36 * h, 4, 10), cm, 0, .3 * h, 0); torso.scale.z = .7; hip.add(torso);
    const head = part(new THREE.SphereGeometry(.105 * h, 14, 10), sm, 0, .68 * h, 0); hip.add(head);
    const hair = part(new THREE.SphereGeometry(.11 * h, 12, 8, 0, 6.28, 0, 1.4), mk({ color: '#1b1410', roughness: .9 }), 0, .7 * h, -.01); hip.add(hair);
    const legs = [], arms = [];
    for (const s of [-1, 1]) {
      const lg = new THREE.Group(); lg.position.set(s * .08 * h, 0, 0); hip.add(lg);
      lg.add(part(new THREE.CapsuleGeometry(.06 * h, .62 * h, 3, 8), pm, 0, -.42 * h, 0)); lg.add(part(new THREE.BoxGeometry(.1 * h, .06, .2 * h), mk({ color: '#eee', roughness: .6 }), 0, -.87 * h, .04)); legs.push(lg);
      const ar = new THREE.Group(); ar.position.set(s * .2 * h, .5 * h, 0); hip.add(ar);
      ar.add(part(new THREE.CapsuleGeometry(.045 * h, .46 * h, 3, 8), cm, 0, -.26 * h, 0)); ar.add(part(new THREE.SphereGeometry(.05 * h, 8, 6), sm, 0, -.53 * h, 0)); arms.push(ar);
    }
    return { g, hip, legs, arms, h };
  }
  const grp = new THREE.Group(); grp.visible = false; scene.add(grp);
  const agents = [];
  const hasTamu = !!room('tamu');
  const roles = [{ n: 'Ayah', kid: false }, { n: 'Ibu', kid: false }, { n: 'Anak', kid: true }];
  if (D.area < 40) roles.pop();
  if (hasTamu && D.id === 't60') roles.push({ n: 'Tamu', kid: false, guest: true });
  roles.forEach((r, i) => {
    const m = person(i, r.kid, r.guest); grp.add(m.g);
    const list = POI.filter(p => r.guest ? (p.who === 'tamu' || p.who === 'semua') : (p.who !== 'tamu')).filter(p => report.find(q => q.p === p).ok);
    const start = r.guest ? [4200, 800] : (list[i % Math.max(1, list.length)] || { x: 4200, y: 800 });
    const a = { ...m, r, list, x: start.x ?? start[0], y: start.y ?? start[1], yaw: 0, path: null, k: 0, wait: 1 + i * 1.3, poi: null, phase: rnd() * 6, sit: 0, label: null };
    agents.push(a);
  });
  // label nama + aktivitas
  function tag(txt) { const c = document.createElement('canvas'); c.width = 384; c.height = 72; const t2 = new THREE.CanvasTexture(c); t2.colorSpace = THREE.SRGBColorSpace;
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t2, depthTest: false, transparent: true })); s.scale.set(.95, .18, 1); s.renderOrder = 12; s.userData.c = c; s.userData.t = t2; grp.add(s); setTag(s, txt); return s; }
  function setTag(s, txt) { const g2 = s.userData.c.getContext('2d'); g2.clearRect(0, 0, 384, 72); g2.fillStyle = 'rgba(29,29,27,.78)'; g2.beginPath(); g2.roundRect(4, 8, 376, 56, 20); g2.fill();
    g2.fillStyle = '#fff'; g2.font = '600 28px Helvetica,Arial'; g2.textAlign = 'center'; g2.fillText(txt, 192, 46); s.userData.t.needsUpdate = true; }
  agents.forEach(a => a.label = tag(a.r.n));
  function next(a) {
    const opts = a.list.filter(p => p !== a.poi && !agents.some(o => o !== a && o.poi === p)); if (!opts.length) { a.wait = 2; return; }
    const p = opts[Math.floor(rnd() * opts.length)], path = astar(a.x, a.y, p.x, p.y);
    if (!path) { a.wait = 1; return; }
    a.poi = p; a.path = path; a.k = 1; setTag(a.label, `${a.r.n} · ${p.name}`);
  }
  function update(dt) {
    if (!grp.visible) return;
    for (const a of agents) {
      let moving = false;
      if (a.path) {
        if (a.sit > 0) { a.sit = Math.max(0, a.sit - dt * 2.5); }
        else { const tgt = a.path[a.k], dx = tgt[0] - a.x, dy = tgt[1] - a.y, d = Math.hypot(dx, dy), sp = (a.r.kid ? 1250 : 1100) * dt;
          // hindari orang lain (tunggu sebentar bila terlalu dekat di depan)
          const blockedBy = agents.find(o => o !== a && Math.hypot(o.x - a.x, o.y - a.y) < 420 && ((o.x - a.x) * dx + (o.y - a.y) * dy) > 0);
          if (blockedBy && !blockedBy.path) { a.x += (-dy / (d || 1)) * sp * .4; a.y += (dx / (d || 1)) * sp * .4; }
          if (d <= sp) { a.x = tgt[0]; a.y = tgt[1]; a.k++; if (a.k >= a.path.length) { a.path = null; a.wait = 5 + rnd() * 7; } }
          else if (!(blockedBy && blockedBy.path && Math.hypot(blockedBy.x - a.x, blockedBy.y - a.y) < 330)) { a.x += dx / d * sp; a.y += dy / d * sp; moving = true; }
          const want = Math.atan2(dx, dy); let dh = want - a.yaw; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); a.yaw += dh * Math.min(1, dt * 9); }
      } else {
        if (a.poi) { let dh = a.poi.face - a.yaw; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); a.yaw += dh * Math.min(1, dt * 5);
          if (a.poi.act === 'sit') a.sit = Math.min(1, a.sit + dt * 2); }
        a.wait -= dt; if (a.wait <= 0) next(a);
      }
      a.phase += dt * (moving ? 9 : 2);
      const sw = moving ? Math.sin(a.phase) * .6 : 0, st = a.poi && !a.path ? a.poi.act : '';
      a.legs[0].rotation.x = sw - a.sit * 1.5; a.legs[1].rotation.x = -sw - a.sit * 1.5;
      a.arms[0].rotation.x = -sw * .8 + (st === 'cook' ? -1.1 + Math.sin(a.phase * 3) * .25 : 0) - a.sit * .4;
      a.arms[1].rotation.x = sw * .8 + (st === 'cook' ? -1.0 : 0) - a.sit * .4;
      let px = a.x, py = a.y; if (a.sit > 0 && a.poi && a.poi.seat) { px += (a.poi.seat[0] - a.poi.x) * a.sit; py += (a.poi.seat[1] - a.poi.y) * a.sit; }
      const gz = groundZ(px, py);
      a.g.position.copy(V(px, py, gz + (moving ? Math.abs(Math.sin(a.phase)) * 25 : 0) - a.sit * 430 * a.h)); a.g.rotation.y = a.yaw + Math.PI;
      // badan menghadap arah jalan: local +z = depan → yaw plan (sin, cos) ke three (sin, -cos)
      a.g.rotation.y = Math.PI - a.yaw;
      a.label.position.copy(V(px, py, gz + 1950 * a.h - a.sit * 400));
    }
  }
  TICK.push(update);
  function setOn(v) { grp.visible = v; $('bPpl').classList.toggle('on', v); $('pplinfo').classList.toggle('hide', !v);
    if (v) { agents.forEach((a, i) => { a.wait = .3 + i * .8; }); } }
  $('pplinfo').innerHTML = `<b>Cek jalur (badan Ø 40 cm)</b><span>${bad.length ? `⚠ ${bad.length} titik tidak terjangkau: ${bad.map(r => r.p.name).join(', ')}` : `✓ ${report.length} titik aktivitas terjangkau dari gerbang, tidak ada yang terhalang`}</span>`;
  $('bPpl').onclick = () => setOn(!grp.visible);
  window.__ppl = { report: report.map(r => ({ name: r.p.name, ok: r.ok })), on: setOn, agents };
  return { setOn };
})();
