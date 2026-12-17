import * as THREE from '/assets/three.module.min.js';

export function initLab(stage, onStep) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const canvas = stage.querySelector('canvas');
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'low-power' });
  } catch (e) { stage.classList.add('nogl'); return null; }
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 100);
  const camBase = new THREE.Vector3(11.8, 9.0, 12.6);
  camera.position.copy(camBase);
  const look = new THREE.Vector3(0.1, 0.55, -0.35);
  camera.lookAt(look);

  scene.add(new THREE.HemisphereLight(0xF4F2E8, 0x0B3A30, 1.15));
  const sun = new THREE.DirectionalLight(0xFFF3DA, 2.1);
  sun.position.set(6, 10, 7);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 });
  sun.shadow.radius = 4;
  sun.shadow.bias = -0.0005;
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0xBE9A44, 0.35);
  fill.position.set(-6, 4, -2);
  scene.add(fill);

  const world = new THREE.Group();
  scene.add(world);

  const M = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.62, metalness: 0.05 }, o));
  const mat = {
    floor: M(0x0D4639, { roughness: 0.95 }),
    wall: M(0x0F5143, { roughness: 0.9 }),
    cab: M(0xEFECE3, { roughness: 0.5 }),
    cabLine: M(0xC9C4B4),
    top: M(0x26333A, { roughness: 0.35 }),
    gold: M(0xBE9A44, { roughness: 0.38, metalness: 0.35 }),
    goldSoft: M(0xD2B46E, { roughness: 0.5, metalness: 0.15 }),
    metal: M(0xA9B4B1, { roughness: 0.3, metalness: 0.6 }),
    glass: new THREE.MeshPhysicalMaterial({ color: 0xCFE9E1, roughness: 0.05, transmission: 0.6, transparent: true, opacity: 0.35, metalness: 0 }),
    crate: M(0xB88F57, { roughness: 0.85 }),
    pallet: M(0x8C6A3D, { roughness: 0.9 }),
    dark: M(0x15211F, { roughness: 0.6 }),
  };

  function box(w, h, d, m, x, y, z, parent, shadow = true) {
    const g = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    g.position.set(x, y, z);
    g.castShadow = shadow; g.receiveShadow = true;
    (parent || world).add(g);
    return g;
  }

  // room
  const room = new THREE.Group(); world.add(room);
  const floor = box(9, 0.12, 7, mat.floor, 0, -0.06, 0, room, false);
  floor.receiveShadow = true;
  box(9, 2.9, 0.12, mat.wall, 0, 1.45, -3.56, room);
  box(0.12, 2.9, 7, mat.wall, -4.56, 1.45, 0, room);
  const grid = new THREE.GridHelper(9, 18, 0xBE9A44, 0xBE9A44);
  grid.material.transparent = true; grid.material.opacity = 0.12; grid.position.y = 0.005; grid.scale.z = 7 / 9;
  room.add(grid);

  // floor markings (step 0)
  const marks = new THREE.Group(); world.add(marks);
  const lineMat = new THREE.LineDashedMaterial({ color: 0xE3C77E, dashSize: 0.16, gapSize: 0.1, transparent: true, opacity: 0.95 });
  function mark(x, z, w, d) {
    const pts = [[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2],[-w/2,-d/2]].map(p => new THREE.Vector3(x + p[0], 0.02, z + p[1]));
    const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), lineMat);
    l.computeLineDistances(); marks.add(l);
  }
  mark(-1.3, -3.1, 4.6, 0.8); mark(2.45, -3.05, 1.9, 0.9); mark(-0.6, 0.1, 4.2, 1.55); mark(-4.15, 1.6, 0.65, 0.65);

  // crates (step 1)
  const crates = new THREE.Group(); world.add(crates);
  [[2.6, 1.9], [3.5, 1.9], [2.6, 2.85], [3.5, 2.85]].forEach(([x, z], i) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); crates.add(g);
    box(0.85, 0.12, 0.85, mat.pallet, 0, 0.06, 0, g);
    const h = i % 2 ? 0.6 : 0.85;
    box(0.78, h, 0.78, mat.crate, 0, 0.12 + h / 2, 0, g);
    box(0.8, 0.03, 0.08, mat.goldSoft, 0, 0.12 + h + 0.005, 0, g, false);
    g.userData.stagger = i;
  });

  // base cabinet row helper
  function cabRow(group, x0, z, n, w, d, faceDir) {
    for (let i = 0; i < n; i++) {
      const x = x0 + i * w + w / 2;
      box(w - 0.02, 0.82, d, mat.cab, x, 0.41 + 0.06, z, group);
      box(w - 0.06, 0.012, 0.01, mat.cabLine, x, 0.62, z + faceDir * (d / 2 + 0.005), group, false);
      box(0.14, 0.02, 0.025, mat.metal, x, 0.7, z + faceDir * (d / 2 + 0.015), group, false);
    }
    box(n * w, 0.06, 0.06, mat.dark, x0 + n * w / 2, 0.03, z, group, false);
  }

  // step 2: furniture pieces (each its own group so they drop in staggered)
  const furniture = [];
  const wallLine = new THREE.Group(); world.add(wallLine); furniture.push(wallLine);
  cabRow(wallLine, -3.6, -3.1, 5, 0.9, 0.7, 1);
  box(4.6, 0.04, 0.78, mat.top, -1.3, 0.92, -3.08, wallLine);
  box(4.6, 0.55, 0.32, mat.cab, -1.3, 1.95, -3.32, wallLine); // wall cabinet
  for (let i = 0; i < 5; i++) box(0.012, 0.5, 0.01, mat.cabLine, -3.6 + i * 0.9 + 0.9, 1.95, -3.155, wallLine, false);

  const hood = new THREE.Group(); world.add(hood); furniture.push(hood);
  box(1.8, 0.82, 0.85, mat.gold, 2.45, 0.47, -3.05, hood); // safety base cabinet (gold)
  box(1.76, 0.012, 0.01, mat.dark, 2.45, 0.62, -2.62, hood, false);
  box(1.8, 0.04, 0.88, mat.top, 2.45, 0.9, -3.04, hood);
  box(1.8, 1.55, 0.12, mat.cab, 2.45, 1.7, -3.42, hood);
  box(0.1, 1.55, 0.9, mat.cab, 1.6, 1.7, -3.03, hood);
  box(0.1, 1.55, 0.9, mat.cab, 3.3, 1.7, -3.03, hood);
  box(1.8, 0.42, 0.9, mat.cab, 2.45, 2.68, -3.03, hood);
  const sash = box(1.6, 0.95, 0.03, mat.glass, 2.45, 1.45, -2.6, hood, false);
  box(1.6, 0.05, 0.05, mat.metal, 2.45, 1.92, -2.6, hood, false);
  box(1.4, 0.1, 0.02, mat.dark, 2.45, 2.62, -2.575, hood, false);
  box(0.36, 0.36, 0.36, mat.metal, 2.45, 3.08, -3.1, hood); // exhaust

  const island = new THREE.Group(); world.add(island); furniture.push(island);
  cabRow(island, -2.7, -0.28, 4, 1.05, 0.7, -1);
  cabRow(island, -2.7, 0.48, 4, 1.05, 0.7, 1);
  box(4.25, 0.05, 1.58, mat.top, -0.6, 0.92, 0.1, island);
  [-2.6, -0.6, 1.4].forEach(x => box(0.05, 0.85, 0.05, mat.metal, x, 1.37, 0.1, island));
  box(4.1, 0.03, 0.32, mat.cab, -0.6, 1.35, 0.1, island);
  box(4.1, 0.03, 0.32, mat.cab, -0.6, 1.78, 0.1, island);
  // a few bottles on shelf
  [-2.2, -1.9, -1.2, -0.2, 0.6, 1.0].forEach((x, i) => {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.2 + (i % 2) * 0.06, 16), i % 3 ? mat.glass : mat.goldSoft);
    b.position.set(x, 1.48 + (i % 2) * 0.03, 0.1); b.castShadow = true; island.add(b);
  });

  const safety = new THREE.Group(); world.add(safety); furniture.push(safety);
  box(0.6, 1.95, 0.6, mat.gold, -4.15, 1.0, 1.6, safety);
  box(0.012, 1.85, 0.01, mat.dark, -3.845, 1.0, 1.6, safety, false);
  box(0.02, 0.3, 0.03, mat.metal, -3.83, 1.05, 1.52, safety, false);
  box(0.02, 0.3, 0.03, mat.metal, -3.83, 1.05, 1.68, safety, false);
  // warning label
  const lab = box(0.01, 0.16, 0.16, mat.dark, -3.84, 1.6, 1.6, safety, false); lab.rotation.x = Math.PI / 4;

  // step 3: media
  const media = new THREE.Group(); world.add(media);
  const bridge = new THREE.Group(); media.add(bridge);
  box(4.0, 0.22, 0.4, mat.cab, -0.6, 2.45, 0.1, bridge);
  box(4.0, 0.03, 0.42, mat.gold, -0.6, 2.34, 0.1, bridge, false);
  [-2.2, -0.6, 1.0].forEach(x => box(0.04, 0.35, 0.04, mat.metal, x, 2.73, 0.1, bridge));
  const tapGeo = new THREE.CylinderGeometry(0.025, 0.025, 0.14, 10);
  for (let i = 0; i < 8; i++) {
    const t = new THREE.Mesh(tapGeo, i % 3 === 0 ? mat.gold : mat.metal);
    t.position.set(-2.4 + i * 0.52, 2.27, 0.1 + (i % 2 ? 0.12 : -0.12)); t.castShadow = true; bridge.add(t);
  }
  const col = new THREE.Group(); media.add(col);
  box(0.24, 1.95, 0.24, mat.cab, 1.85, 1.9, 0.1, col);
  [1.3, 1.55, 1.8].forEach(y => box(0.06, 0.06, 0.08, mat.gold, 1.85, y, 0.25, col, false));
  // pipes to wall line
  const pipeMat = mat.gold;
  [-3.2, -2.4].forEach((x, i) => {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.0, 10), pipeMat);
    p.position.set(x, 2.45, -3.36 + i * 0.06); media.add(p);
  });
  box(4.6, 0.08, 0.1, mat.gold, -1.3, 1.08, -3.42, media, false); // wall media strip
  for (let i = 0; i < 6; i++) box(0.06, 0.07, 0.06, mat.metal, -3.3 + i * 0.8, 1.08, -3.35, media, false);

  // step 4: handover glow ring
  const ringMat = new THREE.MeshBasicMaterial({ color: 0xE3C77E, transparent: true, opacity: 0 });
  const ring = new THREE.Mesh(new THREE.RingGeometry(4.6, 4.68, 96), ringMat);
  ring.rotation.x = -Math.PI / 2; ring.position.y = 0.02; world.add(ring);

  // animation targets
  const parts = [];
  function reg(obj, step, delay = 0, from = 2.6) {
    obj.userData.base = obj.position.clone();
    parts.push({ obj, step, delay, from, t: 0 });
  }
  marks.userData.isMarks = true;
  reg(marks, 0, 0, 0);
  crates.children.forEach((c, i) => reg(c, 1, i * 0.12));
  furniture.forEach((f, i) => reg(f, 2, i * 0.18));
  reg(bridge, 3, 0, 1.6); reg(col, 3, 0.15, 1.6);
  media.children.filter(c => c !== bridge && c !== col).forEach((c, i) => { c.userData.fadeOnly = true; reg(c, 3, 0.25, 0); });

  let step = 0, target = 0;
  const vis = (p, s) => {
    if (p.step === 1) return s === 1;          // crates only during delivery
    if (p.step === 0) return s <= 1;           // marks until delivery done
    return s >= p.step;
  };
  const easeOut = x => 1 - Math.pow(1 - x, 3);
  const easeBack = x => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

  function apply(p) {
    const k = Math.max(0, Math.min(1, p.t));
    const o = p.obj;
    o.visible = k > 0.001;
    if (p.from) {
      o.position.y = p.obj.userData.base.y + (1 - easeOut(k)) * p.from;
      const s = 0.9 + 0.1 * easeBack(k); o.scale.setScalar(Math.max(0.001, s));
    } else {
      o.scale.setScalar(Math.max(0.001, k));
      if (o.userData.isMarks) { o.scale.set(1, 1, 1); lineMat.opacity = 0.95 * k; }
    }
  }

  // interaction
  let rotY = -0.18, rotTarget = -0.18, dragging = false, lx = 0, userTouched = false;
  world.rotation.y = rotY;
  canvas.addEventListener('pointerdown', e => { dragging = true; lx = e.clientX; userTouched = true; canvas.setPointerCapture(e.pointerId); stage.classList.add('grab'); kick(); });
  canvas.addEventListener('pointermove', e => { if (!dragging) return; rotTarget += (e.clientX - lx) * 0.006; rotTarget = Math.max(-1.1, Math.min(0.9, rotTarget)); lx = e.clientX; kick(); });
  const up = () => { dragging = false; stage.classList.remove('grab'); };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);

  function resize() {
    const r = stage.getBoundingClientRect();
    const w = Math.max(1, r.width), h = Math.max(1, r.height);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.fov = w / h < 1 ? 38 : 26;
    camera.updateProjectionMatrix();
    kick();
  }
  new ResizeObserver(resize).observe(stage);

  let running = false, visible = true, last = 0, clock = 0;
  function frame(now) {
    const dt = Math.min(0.05, (now - (last || now)) / 1000); last = now; clock += dt;
    let busy = dragging || Math.abs(rotTarget - rotY) > 0.0005;
    for (const p of parts) {
      const want = vis(p, target) ? 1 : 0;
      const speed = want ? 1.25 : 2.2;
      if (want && p.t < 1) {
        p.wait = (p.wait || 0) + dt;
        if (p.wait >= p.delay) { p.t = Math.min(1, p.t + dt * speed); busy = true; }
      } else if (!want && p.t > 0) { p.t = Math.max(0, p.t - dt * speed); p.wait = 0; busy = true; }
      if (!want) p.wait = 0;
      apply(p);
    }
    // handover ring
    if (target === 4) { const ph = (clock * 0.45) % 1; ring.scale.setScalar(0.35 + ph * 0.8); ringMat.opacity = 0.55 * (1 - ph); busy = true; }
    else ringMat.opacity = 0;
    // idle sway
    if (!userTouched && !reduce) { rotTarget = -0.18 + Math.sin(clock * 0.25) * 0.22; busy = true; }
    rotY += (rotTarget - rotY) * Math.min(1, dt * 6);
    world.rotation.y = rotY;
    renderer.render(scene, camera);
    if ((busy || target === 4) && visible) requestAnimationFrame(frame); else running = false;
  }
  function kick() { if (!running && visible) { running = true; last = 0; requestAnimationFrame(frame); } }

  new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible) kick(); }, { threshold: 0.05 }).observe(stage);

  function go(s) {
    target = step = s;
    if (reduce) { for (const p of parts) { p.t = vis(p, s) ? 1 : 0; apply(p); } renderer.render(scene, camera); }
    onStep && onStep(s);
    kick();
  }
  for (const p of parts) apply(p);
  resize();
  return { go, get step() { return step; } };
}
