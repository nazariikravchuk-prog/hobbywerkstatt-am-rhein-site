import * as THREE from '/assets/three.module.min.js';
import { RoomEnvironment } from '/assets/roomenv.js';

const TXT = {
  de: { hood: 'Laborabzug mit Luftstromüberwachung', frame: 'C-Gestell mit hängenden Unterschränken', ceil: 'Deckenversorgung: Gase, Strom, Daten', safe: 'Sicherheitsschrank Typ 90', shower: 'Notdusche & Augendusche', sink: 'Spültisch mit Laborarmatur', shelf: 'Reagenzienaufsatz' },
  en: { hood: 'Fume hood with airflow monitor', frame: 'C-frame with suspended base units', ceil: 'Ceiling services: gases, power, data', safe: 'Type 90 safety cabinet', shower: 'Emergency & eye shower', sink: 'Sink unit with lab fitting', shelf: 'Reagent shelf' }
};

export function initLab(stage) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const lang = (document.documentElement.lang || 'de').slice(0, 2) === 'en' ? 'en' : 'de';
  const T = TXT[lang];
  const canvas = stage.querySelector('canvas');
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }); }
  catch (e) { stage.classList.add('nogl'); return null; }
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(renderer), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 100);
  const CAM = [
    { p: [6.5, 13.5, 8.5], l: [-0.2, 0, -0.4] },
    { p: [10.5, 8.0, 11.5], l: [0.6, 0.4, 0.2] },
    { p: [11.8, 9.0, 12.6], l: [0.1, 0.55, -0.35] },
    { p: [10.2, 6.9, 11.2], l: [0.2, 1.0, -0.7] },
    { p: [12.2, 8.6, 12.8], l: [0.0, 0.8, -0.4] }
  ];
  const camPos = new THREE.Vector3(...CAM[0].p), camLook = new THREE.Vector3(...CAM[0].l);
  const camPosT = camPos.clone(), camLookT = camLook.clone();
  let camFactor = 1;

  scene.add(new THREE.HemisphereLight(0xF4F2E8, 0x0B3A30, 0.55));
  const sun = new THREE.DirectionalLight(0xFFF1D6, 1.9);
  sun.position.set(6, 11, 7);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 });
  sun.shadow.radius = 5; sun.shadow.bias = -0.0004;
  scene.add(sun);
  const rim = new THREE.DirectionalLight(0xBE9A44, 0.45); rim.position.set(-7, 5, -3); scene.add(rim);
  const boomLight = new THREE.PointLight(0xFFE6B0, 0, 5, 1.6); boomLight.position.set(-0.8, 2.05, 0.1); scene.add(boomLight);

  const world = new THREE.Group(); scene.add(world);

  const M = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.55, metalness: 0.05, envMapIntensity: 0.6 }, o));
  const mat = {
    floor: M(0x0E463A, { roughness: 0.7, envMapIntensity: 0.35 }),
    wall: M(0x105244, { roughness: 0.92, envMapIntensity: 0.2 }),
    frame: M(0xD8DCDA, { roughness: 0.35, metalness: 0.4 }),
    cab: M(0xF3F1EA, { roughness: 0.42 }),
    front: M(0xFAF9F4, { roughness: 0.35 }),
    top: M(0x1F2A30, { roughness: 0.28, envMapIntensity: 0.9 }),
    gold: M(0xC7A24C, { roughness: 0.32, metalness: 0.45 }),
    goldSoft: M(0xD7BC77, { roughness: 0.45, metalness: 0.2 }),
    steel: M(0xC3CBCB, { roughness: 0.18, metalness: 0.9, envMapIntensity: 1.0 }),
    dark: M(0x141D1C, { roughness: 0.5 }),
    glass: new THREE.MeshPhysicalMaterial({ color: 0xE3F2EE, roughness: 0.04, metalness: 0, transmission: 0.85, thickness: 0.02, transparent: true, opacity: 0.42, envMapIntensity: 1.2 }),
    crate: M(0xB68D55, { roughness: 0.85 }),
    pallet: M(0x7E5F37, { roughness: 0.9 }),
    led: M(0x0A2A1A, { emissive: 0x39E07A, emissiveIntensity: 0 }),
    lamp: M(0xFFF6E0, { emissive: 0xFFE7B5, emissiveIntensity: 0 }),
    green: M(0x1F8F4E, { emissive: 0x1FAF5E, emissiveIntensity: 0 }),
    blue: M(0x2D6FB0, { roughness: 0.4 }), red: M(0xB03A2E, { roughness: 0.4 }), yellow: M(0xE0B83A, { roughness: 0.4 }), black: M(0x202020, { roughness: 0.4 })
  };
  const glow = [mat.led, mat.lamp, mat.green];

  function box(w, h, d, m, x, y, z, parent, shadow = true) {
    const g = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    g.position.set(x, y, z); g.castShadow = shadow; g.receiveShadow = true;
    (parent || world).add(g); return g;
  }
  function cyl(r, h, m, x, y, z, parent, seg = 14, rotX = 0) {
    const g = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), m);
    g.position.set(x, y, z); g.rotation.x = rotX; g.castShadow = true; (parent || world).add(g); return g;
  }
  const G = (p) => { const g = new THREE.Group(); (p || world).add(g); return g; };

  // ---------- room ----------
  const room = G();
  const fl = box(9.2, 0.12, 7.2, mat.floor, 0, -0.06, 0, room, false); fl.receiveShadow = true;
  box(9.2, 3.0, 0.14, mat.wall, 0, 1.5, -3.6, room);
  box(0.14, 3.0, 7.2, mat.wall, -4.6, 1.5, 0, room);
  box(9.2, 0.1, 0.02, mat.gold, 0, 0.05, -3.52, room, false);
  box(0.02, 0.1, 7.2, mat.gold, -4.52, 0.05, 0, room, false);
  const grid = new THREE.GridHelper(9.2, 23, 0xBE9A44, 0xBE9A44);
  grid.material.transparent = true; grid.material.opacity = 0.08; grid.position.y = 0.004; grid.scale.z = 7.2 / 9.2; room.add(grid);
  box(0.04, 1.1, 2.4, mat.glass, -4.52, 1.9, -1.2, room, false);

  // ---------- step 0: floor plan ----------
  const marks = G();
  const lineMat = new THREE.LineDashedMaterial({ color: 0xE3C77E, dashSize: 0.16, gapSize: 0.1, transparent: true, opacity: 0.95 });
  const mark = (x, z, w, d) => {
    const pts = [[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2],[-w/2,-d/2]].map(p => new THREE.Vector3(x + p[0], 0.02, z + p[1]));
    const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), lineMat); l.computeLineDistances(); marks.add(l);
  };
  mark(-1.8, -3.12, 4.8, 0.78); mark(2.7, -3.07, 3.0, 0.9); mark(-0.8, 0.1, 4.2, 1.6); mark(-4.15, 1.4, 0.65, 0.65); mark(-4.15, 2.75, 0.7, 0.7);
  marks.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-3.9, 0.02, -2.45), new THREE.Vector3(0.3, 0.02, -2.45)]), lineMat));

  // ---------- step 1: delivery ----------
  const crates = G();
  [[2.4, 1.7], [3.35, 1.7], [2.4, 2.7], [3.35, 2.7], [1.45, 2.7]].forEach(([x, z], i) => {
    const g = G(crates); g.position.set(x, 0, z);
    box(0.86, 0.12, 0.86, mat.pallet, 0, 0.06, 0, g);
    const h = [0.85, 0.6, 0.7, 0.95, 0.5][i];
    box(0.78, h, 0.78, mat.crate, 0, 0.12 + h / 2, 0, g);
    box(0.8, 0.02, 0.1, mat.goldSoft, 0, 0.12 + h + 0.006, 0, g, false);
    box(0.2, 0.14, 0.005, mat.front, 0.15, 0.12 + h * 0.6, 0.392, g, false);
  });

  // ---------- step 2: furniture ----------
  function cBench(x0, len, z, depth, face, parts, pattern) {
    const n = Math.round(len / 1.2);
    for (let i = 0; i <= n; i++) {
      const x = x0 + i * (len / n);
      const zb = z - face * (depth / 2 - 0.04);
      box(0.05, 0.86, 0.06, mat.frame, x, 0.45, zb, parts.frames);
      box(0.05, 0.06, depth - 0.06, mat.frame, x, 0.84, z, parts.frames);
      box(0.05, 0.05, depth * 0.55, mat.frame, x, 0.04, zb + face * depth * 0.24, parts.frames);
    }
    box(len, 0.04, 0.04, mat.frame, x0 + len / 2, 0.8, z - face * (depth / 2 - 0.06), parts.frames, false);
    box(len + 0.04, 0.03, depth + 0.02, mat.top, x0 + len / 2, 0.885, z, parts.tops);
    box(len + 0.04, 0.008, 0.012, mat.gold, x0 + len / 2, 0.878, z + face * (depth / 2 + 0.012), parts.tops, false);
    const slots = Math.round(len / 0.6);
    for (let i = 0; i < slots; i++) {
      const kind = pattern[i % pattern.length];
      const x = x0 + i * (len / slots) + len / slots / 2, w = len / slots - 0.03;
      const g = G(parts.cabs); g.userData.slide = face;
      const fz = z + face * (depth / 2 - 0.045);
      if (kind === 's') {
        box(w, 0.54, depth - 0.14, mat.cab, x, 0.52, z + face * 0.02, g);
        box(w - 0.02, 0.24, 0.012, mat.front, x, 0.66, fz, g, false);
        box(w - 0.02, 0.26, 0.012, mat.front, x, 0.39, fz, g, false);
        box(w * 0.4, 0.015, 0.02, mat.steel, x, 0.75, z + face * (depth / 2 - 0.03), g, false);
        box(w * 0.4, 0.015, 0.02, mat.steel, x, 0.49, z + face * (depth / 2 - 0.03), g, false);
      } else if (kind === 'm') {
        box(w - 0.04, 0.6, depth - 0.2, mat.cab, x, 0.38, z + face * 0.02, g);
        box(w - 0.06, 0.58, 0.012, mat.front, x, 0.38, z + face * (depth / 2 - 0.08), g, false);
        box(w * 0.4, 0.015, 0.02, mat.steel, x, 0.62, z + face * (depth / 2 - 0.065), g, false);
        [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) => cyl(0.03, 0.05, mat.black, x + a * (w / 2 - 0.08), 0.04, z + b * (depth / 2 - 0.16), g, 10, Math.PI / 2));
      } else {
        cyl(0.17, 0.04, mat.dark, x, 0.62, z + face * 0.2, g, 20);
        cyl(0.025, 0.58, mat.steel, x, 0.32, z + face * 0.2, g);
        cyl(0.2, 0.02, mat.steel, x, 0.03, z + face * 0.2, g, 20);
      }
    }
  }

  const wallLine = { frames: G(), tops: G(), cabs: G() };
  cBench(-4.2, 4.8, -3.12, 0.78, 1, wallLine, 'ssmhss');
  const sink = G(wallLine.tops);
  box(0.5, 0.18, 0.4, mat.dark, -3.75, 0.8, -3.1, sink, false);
  cyl(0.018, 0.42, mat.steel, -3.75, 1.1, -3.38, sink);
  const arc = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.016, 10, 24, Math.PI), mat.steel);
  arc.position.set(-3.75, 1.31, -3.26); arc.rotation.y = Math.PI / 2; arc.castShadow = true; sink.add(arc);
  const upper = G(wallLine.tops);
  box(4.0, 0.7, 0.36, mat.cab, -1.4, 2.05, -3.34, upper);
  for (let i = 0; i < 5; i++) {
    const x = -3.2 + i * 0.8;
    box(0.76, 0.64, 0.012, mat.glass, x, 2.05, -3.155, upper, false);
    box(0.012, 0.3, 0.02, mat.steel, x + 0.33, 1.95, -3.14, upper, false);
  }

  const hoods = { frames: G(), tops: G(), cabs: G() };
  [1.95, 3.45].forEach((cx) => {
    const b = hoods.frames;
    box(1.46, 0.84, 0.82, mat.gold, cx, 0.46, -3.08, hoods.cabs);
    box(0.012, 0.74, 0.01, mat.dark, cx, 0.46, -2.665, hoods.cabs, false);
    box(1.48, 0.03, 0.86, mat.top, cx, 0.9, -3.07, hoods.tops);
    box(0.08, 1.62, 0.86, mat.cab, cx - 0.71, 1.73, -3.07, b);
    box(0.08, 1.62, 0.86, mat.cab, cx + 0.71, 1.73, -3.07, b);
    box(1.48, 1.62, 0.06, mat.cab, cx, 1.73, -3.47, b);
    box(1.3, 1.25, 0.02, mat.dark, cx, 1.55, -3.4, b, false);
    box(1.48, 0.46, 0.86, mat.cab, cx, 2.77, -3.07, b);
    box(1.32, 0.14, 0.012, mat.dark, cx, 2.84, -2.633, b, false);
    box(0.06, 0.04, 0.01, mat.led, cx + 0.5, 2.84, -2.625, b, false);
    box(0.14, 0.2, 0.03, mat.dark, cx + 0.71, 1.45, -2.62, b, false);
    box(0.08, 0.04, 0.01, mat.led, cx + 0.71, 1.5, -2.603, b, false);
    box(1.28, 0.03, 0.6, mat.lamp, cx, 2.52, -3.1, b, false);
    const sash = G(hoods.tops);
    box(1.34, 0.9, 0.015, mat.glass, cx, 1.55, -2.64, sash, false);
    box(1.36, 0.05, 0.05, mat.steel, cx, 2.02, -2.62, sash, false);
    box(1.36, 0.03, 0.03, mat.steel, cx, 1.1, -2.62, sash, false);
    cyl(0.16, 0.5, mat.steel, cx, 3.25, -3.1, b, 24);
  });

  const island = { frames: G(), tops: G(), cabs: G() };
  cBench(-2.9, 4.2, -0.27, 0.78, -1, island, 'shsmsh');
  cBench(-2.9, 4.2, 0.47, 0.78, 1, island, 'hsmshs');
  const shelf = G(island.tops);
  [-2.85, -0.8, 1.25].forEach(x => box(0.04, 0.95, 0.06, mat.frame, x, 1.38, 0.1, shelf));
  box(4.15, 0.02, 0.34, mat.glass, -0.8, 1.34, 0.1, shelf, false);
  box(4.15, 0.02, 0.34, mat.glass, -0.8, 1.76, 0.1, shelf, false);
  [-2.5, -2.3, -1.7, -1.1, -0.4, 0.2, 0.75, 1.0].forEach((x, i) => {
    const h = 0.16 + (i % 3) * 0.05;
    cyl(0.045, h, i % 4 === 1 ? mat.goldSoft : mat.glass, x, 1.35 + h / 2, 0.1 + (i % 2 ? 0.06 : -0.06), shelf, 16);
    if (i % 2) cyl(0.03, h * 0.9, mat.glass, x, 1.77 + h * 0.45, 0.1, shelf, 12);
  });
  const flask = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.22, 20, 1, true), mat.glass);
  flask.position.set(0.5, 1.01, 0.55); island.tops.add(flask);

  const safe = { frames: G(), tops: G(), cabs: G() };
  box(0.6, 1.95, 0.6, mat.gold, -4.15, 0.99, 1.4, safe.cabs);
  box(0.01, 1.85, 0.012, mat.dark, -3.845, 0.99, 1.4, safe.cabs, false);
  box(0.02, 0.28, 0.03, mat.steel, -3.835, 1.05, 1.33, safe.cabs, false);
  box(0.02, 0.28, 0.03, mat.steel, -3.835, 1.05, 1.47, safe.cabs, false);
  const warn = box(0.008, 0.15, 0.15, mat.yellow, -3.84, 1.62, 1.4, safe.cabs, false); warn.rotation.x = Math.PI / 4;
  cyl(0.06, 1.1, mat.steel, -4.25, 2.5, 1.4, safe.cabs);

  // ---------- step 3: media & safety ----------
  const media = G();
  const boom = G(media);
  box(3.6, 0.16, 0.5, mat.cab, -0.8, 2.25, 0.1, boom);
  box(3.6, 0.012, 0.44, mat.lamp, -0.8, 2.165, 0.1, boom, false);
  box(3.62, 0.03, 0.52, mat.gold, -0.8, 2.34, 0.1, boom, false);
  [-2.3, -0.8, 0.7].forEach(x => cyl(0.03, 0.85, mat.steel, x, 2.8, 0.1, boom));
  const capMats = [mat.blue, mat.red, mat.yellow, mat.black];
  for (let i = 0; i < 6; i++) {
    const x = -2.4 + i * 0.64;
    [-1, 1].forEach(s => {
      cyl(0.016, 0.12, mat.steel, x, 2.11, 0.1 + s * 0.17, boom, 10);
      cyl(0.024, 0.03, capMats[(i + (s > 0 ? 1 : 0)) % 4], x, 2.04, 0.1 + s * 0.17, boom, 12);
    });
    box(0.08, 0.06, 0.03, mat.front, x + 0.3, 2.13, 0.3, boom, false);
  }
  const duct = G(media);
  box(4.8, 0.12, 0.09, mat.cab, -1.8, 1.08, -3.47, duct);
  box(4.8, 0.012, 0.095, mat.gold, -1.8, 1.145, -3.47, duct, false);
  for (let i = 0; i < 8; i++) {
    const x = -4.0 + i * 0.6;
    box(0.07, 0.06, 0.02, mat.front, x, 1.08, -3.42, duct, false);
    cyl(0.014, 0.1, mat.steel, x + 0.25, 1.08, -3.37, duct, 10, Math.PI / 2);
    cyl(0.02, 0.03, capMats[i % 4], x + 0.25, 1.08, -3.31, duct, 10, Math.PI / 2);
  }
  [-4.35, 0.5].forEach(x => cyl(0.03, 2.0, mat.goldSoft, x, 2.1, -3.46, duct));
  const fit = G(media);
  [1.95, 3.45].forEach(cx => [-0.62, 0.62].forEach(dx => { cyl(0.012, 0.09, mat.steel, cx + dx, 1.15, -3.1, fit, 8); cyl(0.02, 0.025, capMats[dx > 0 ? 0 : 2], cx + dx, 1.2, -3.1, fit, 10); }));
  const shower = G(media);
  cyl(0.03, 2.4, mat.steel, -4.2, 1.2, 2.75, shower);
  cyl(0.15, 0.06, mat.green, -4.05, 2.3, 2.75, shower, 24);
  box(0.25, 0.03, 0.03, mat.steel, -4.12, 2.36, 2.75, shower, false);
  cyl(0.012, 0.5, mat.steel, -3.95, 1.95, 2.75, shower, 8);
  box(0.06, 0.12, 0.03, mat.green, -3.95, 1.68, 2.75, shower, false);
  const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.08, 0.1, 20, 1, true), mat.steel);
  bowl.position.set(-4.0, 1.0, 2.75); shower.add(bowl);
  box(0.02, 0.28, 0.28, mat.green, -4.52, 2.6, 2.75, shower, false);
  box(0.008, 0.12, 0.04, mat.front, -4.505, 2.6, 2.75, shower, false);
  box(0.008, 0.04, 0.12, mat.front, -4.505, 2.6, 2.75, shower, false);

  const ringMat = new THREE.MeshBasicMaterial({ color: 0xE3C77E, transparent: true, opacity: 0 });
  const ring = new THREE.Mesh(new THREE.RingGeometry(4.6, 4.66, 120), ringMat);
  ring.rotation.x = -Math.PI / 2; ring.position.set(-0.4, 0.02, -0.4); world.add(ring);

  // ---------- animation registry ----------
  const parts = [];
  function reg(obj, step, delay, mode, amount) { obj.userData.base = obj.position.clone(); parts.push({ obj, step, delay, mode, amount, t: 0, wait: 0 }); }
  reg(marks, 0, 0, 'fade', 0);
  crates.children.forEach((c, i) => reg(c, 1, i * 0.1, 'drop', 2.4));
  [wallLine, hoods, island, safe].forEach((b, i) => {
    reg(b.frames, 2, i * 0.12, 'drop', 2.2);
    reg(b.tops, 2, 0.45 + i * 0.12, 'drop', 1.6);
    b.cabs.children.forEach((c, j) => reg(c, 2, 0.9 + i * 0.1 + j * 0.035, c.userData.slide ? 'slide' : 'drop', c.userData.slide ? 1.4 * c.userData.slide : 1.8));
  });
  media.children.forEach((c, i) => reg(c, 3, i * 0.18, 'drop', 1.2));

  const vis = (p, s) => p.step === 1 ? s === 1 : p.step === 0 ? s <= 1 : s >= p.step;
  const easeOut = x => 1 - Math.pow(1 - x, 3);
  const easeBack = x => { const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  function apply(p) {
    const k = Math.max(0, Math.min(1, p.t)), o = p.obj, b = o.userData.base;
    o.visible = k > 0.001;
    if (p.mode === 'drop') { o.position.y = b.y + (1 - easeOut(k)) * p.amount; o.scale.setScalar(0.92 + 0.08 * easeBack(k)); }
    else if (p.mode === 'slide') { o.position.z = b.z + (1 - easeOut(k)) * p.amount; }
    else { lineMat.opacity = 0.95 * k; }
  }

  // ---------- hotspots ----------
  const hsWrap = document.createElement('div'); hsWrap.className = 'hs-wrap'; hsWrap.setAttribute('aria-hidden', 'true'); stage.appendChild(hsWrap);
  const HS = [
    { k: 'hood', p: [2.7, 2.95, -2.6], side: 'l', dy: -30 },
    { k: 'ceil', p: [-0.2, 2.2, 0.35], side: 'r', dy: -34 },
    { k: 'frame', p: [-1.4, 0.5, 0.85], side: 'r', dy: 26 },
    { k: 'shower', p: [-4.0, 2.35, 2.75], side: 'r', dy: 0 },
    { k: 'safe', p: [-3.85, 1.2, 1.4], side: 'r', dy: 30 }
  ].map((h, i) => {
    const el = document.createElement('div'); el.className = 'hs' + (h.side === 'l' ? ' left' : ''); el.style.setProperty('--i', i); el.style.setProperty('--dy', h.dy + 'px');
    el.innerHTML = '<i></i><span>' + T[h.k] + '</span>'; hsWrap.appendChild(el);
    return { el, v: new THREE.Vector3(...h.p) };
  });
  const tmp = new THREE.Vector3();
  function placeHotspots(w, h) {
    for (const s of HS) {
      tmp.copy(s.v).applyMatrix4(world.matrixWorld).project(camera);
      s.el.style.transform = `translate(${((tmp.x * 0.5 + 0.5) * w).toFixed(1)}px, ${((-tmp.y * 0.5 + 0.5) * h).toFixed(1)}px)`;
    }
  }

  // ---------- interaction ----------
  let rotY = -0.15, rotTarget = -0.15, dragging = false, lx = 0, touched = false;
  canvas.addEventListener('pointerdown', e => { dragging = true; lx = e.clientX; touched = true; canvas.setPointerCapture(e.pointerId); stage.classList.add('grab'); kick(); });
  canvas.addEventListener('pointermove', e => { if (!dragging) return; rotTarget = Math.max(-1.15, Math.min(0.95, rotTarget + (e.clientX - lx) * 0.006)); lx = e.clientX; kick(); });
  const up = () => { dragging = false; stage.classList.remove('grab'); };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);

  let W = 1, H = 1, target = 0;
  function setCam(s, snap) {
    const c = CAM[s];
    camPosT.set(c.p[0] * camFactor, c.p[1] * camFactor, c.p[2] * camFactor); camLookT.set(...c.l);
    if (snap || reduce) { camPos.copy(camPosT); camLook.copy(camLookT); }
  }
  function resize() {
    const r = stage.getBoundingClientRect(); W = Math.max(1, r.width); H = Math.max(1, r.height);
    renderer.setSize(W, H, false); camera.aspect = W / H;
    camFactor = W / H < 0.9 ? 1.45 : W / H < 1.05 ? 1.3 : W / H < 1.2 ? 1.12 : 1;
    camera.updateProjectionMatrix(); setCam(target, true); kick();
  }

  let running = false, visible = true, last = 0, clock = 0;
  function frame(now) {
    const dt = Math.min(0.05, (now - (last || now)) / 1000); last = now; clock += dt;
    let busy = dragging || Math.abs(rotTarget - rotY) > 0.0005 || camPos.distanceToSquared(camPosT) > 1e-4;
    for (const p of parts) {
      const want = vis(p, target);
      if (want && p.t < 1) { p.wait += dt; if (p.wait >= p.delay) p.t = Math.min(1, p.t + dt * 1.25); busy = true; }
      else if (!want && p.t > 0) { p.t = Math.max(0, p.t - dt * 1.4); busy = true; }
      if (!want) p.wait = 0;
      apply(p);
    }
    const lit = target >= 3 ? 1 : 0;
    for (const m of glow) { const goal = lit * (m === mat.lamp ? 1.4 : 1.8); if (Math.abs(m.emissiveIntensity - goal) > 0.01) { m.emissiveIntensity += (goal - m.emissiveIntensity) * Math.min(1, dt * 3); busy = true; } }
    boomLight.intensity += (lit * 2.2 - boomLight.intensity) * Math.min(1, dt * 3);
    if (target === 4 && !reduce) { const ph = (clock * 0.4) % 1; ring.scale.setScalar(0.3 + ph * 0.85); ringMat.opacity = 0.5 * (1 - ph); busy = true; } else ringMat.opacity = 0;
    if (!touched && !reduce) { rotTarget = -0.15 + Math.sin(clock * 0.22) * 0.2; busy = true; }
    rotY += (rotTarget - rotY) * Math.min(1, dt * 6); world.rotation.y = rotY;
    camPos.lerp(camPosT, Math.min(1, dt * 1.3)); camLook.lerp(camLookT, Math.min(1, dt * 1.3));
    camera.position.copy(camPos); camera.lookAt(camLook);
    world.updateMatrixWorld();
    placeHotspots(W, H);
    renderer.render(scene, camera);
    if (busy && visible) requestAnimationFrame(frame); else running = false;
  }
  function kick() { if (!running && visible) { running = true; last = 0; requestAnimationFrame(frame); } }
  new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible) kick(); }, { threshold: 0.05 }).observe(stage);
  new ResizeObserver(resize).observe(stage);

  function go(s) {
    target = s; setCam(s);
    stage.classList.toggle('hs-on', s === 4);
    if (reduce) { for (const p of parts) { p.t = vis(p, s) ? 1 : 0; apply(p); } for (const m of glow) m.emissiveIntensity = s >= 3 ? 1.6 : 0; }
    kick();
  }
  for (const p of parts) apply(p);
  resize();
  return { go };
}
