// Background scene for cmd.stopslop.so. Bundled with esbuild into app/static/scene.min.js
// (npm run build). Mode comes from <body data-scene="login|dash">.
import {
  AdditiveBlending, BufferAttribute, BufferGeometry, CanvasTexture, Color, Group, IcosahedronGeometry,
  LineBasicMaterial, LineLoop, LineSegments, Mesh, MeshBasicMaterial, PerspectiveCamera, Points,
  PointsMaterial, Scene, SphereGeometry, Vector3, WebGLRenderer, WireframeGeometry,
} from "three";

const TEAL = new Color("#4fd1c5");
const VIOLET = new Color("#8b5cf6");
const AMBER = new Color("#f6ad55");

const mode = document.body.dataset.scene || "login";
const canvas = document.getElementById("bg");
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
const small = Math.min(innerWidth, innerHeight) < 600;

let renderer;
try {
  renderer = new WebGLRenderer({ canvas, antialias: !small, alpha: true, powerPreference: "low-power" });
} catch (e) {
  canvas.remove();          // CSS gradient stays as the fallback
  throw e;
}
renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 2));

const scene = new Scene();
const camera = new PerspectiveCamera(55, 1, 0.1, 200);
camera.position.set(0, 0, mode === "dash" ? 13 : 11);

// soft round glow sprite, drawn once
function glowTexture() {
  const c = document.createElement("canvas");
  c.width = c.height = 64;
  const g = c.getContext("2d");
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, "rgba(255,255,255,1)");
  r.addColorStop(0.25, "rgba(255,255,255,.55)");
  r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r;
  g.fillRect(0, 0, 64, 64);
  return new CanvasTexture(c);
}
const glow = glowTexture();
const pointsMat = (color, size, opacity = 1) => new PointsMaterial({
  color, size, map: glow, transparent: true, opacity, depthWrite: false, blending: AdditiveBlending, sizeAttenuation: true,
});

// ------------------------------------------------------------------ starfield (both modes)
function starfield(n) {
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const r = 30 + Math.random() * 60, t = Math.random() * Math.PI * 2, p = Math.acos(2 * Math.random() - 1);
    pos.set([r * Math.sin(p) * Math.cos(t), r * Math.sin(p) * Math.sin(t), r * Math.cos(p)], i * 3);
  }
  const geo = new BufferGeometry();
  geo.setAttribute("position", new BufferAttribute(pos, 3));
  return new Points(geo, pointsMat(new Color("#9fb3c8"), 0.35, 0.55));
}
const stars = starfield(small ? 500 : 1200);
scene.add(stars);

// ------------------------------------------------------------------ the core (both modes)
// fibonacci sphere of glowing points + wireframe icosahedron shells
const core = new Group();
scene.add(core);
const N = small ? 1400 : 3200;
const base = new Float32Array(N * 3);
for (let i = 0; i < N; i++) {
  const y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), th = i * Math.PI * (3 - Math.sqrt(5));
  base.set([Math.cos(th) * r, y, Math.sin(th) * r], i * 3);
}
const corePos = base.slice();
const coreGeo = new BufferGeometry();
coreGeo.setAttribute("position", new BufferAttribute(corePos, 3));
const coreColors = new Float32Array(N * 3);
for (let i = 0; i < N; i++) {
  const c = TEAL.clone().lerp(VIOLET, (base[i * 3 + 1] + 1) / 2);
  coreColors.set([c.r, c.g, c.b], i * 3);
}
coreGeo.setAttribute("color", new BufferAttribute(coreColors, 3));
const coreMat = pointsMat(0xffffff, small ? 0.09 : 0.07);
coreMat.vertexColors = true;
const corePoints = new Points(coreGeo, coreMat);
const R = mode === "dash" ? 2.2 : 2.8;
corePoints.scale.setScalar(R);
core.add(corePoints);

const shell = new LineSegments(new WireframeGeometry(new IcosahedronGeometry(R * 0.62, 1)),
  new LineBasicMaterial({ color: TEAL, transparent: true, opacity: 0.35, blending: AdditiveBlending }));
const shell2 = new LineSegments(new WireframeGeometry(new IcosahedronGeometry(R * 1.25, 0)),
  new LineBasicMaterial({ color: VIOLET, transparent: true, opacity: 0.18, blending: AdditiveBlending }));
core.add(shell, shell2);
const heart = new Mesh(new SphereGeometry(R * 0.11, 24, 24),
  new MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, blending: AdditiveBlending }));
const halo = new Points(new BufferGeometry().setAttribute("position", new BufferAttribute(new Float32Array(3), 3)),
  pointsMat(TEAL, R * 1.6, 0.55));
const halo2 = new Points(new BufferGeometry().setAttribute("position", new BufferAttribute(new Float32Array(3), 3)),
  pointsMat(VIOLET, R * 3.4, 0.22));
core.add(heart, halo, halo2);

// ------------------------------------------------------------------ dash: pipeline stages orbiting the core
const stages = [];
const pulses = [];
if (mode === "dash") {
  const names = (document.body.dataset.stages || "").split(",").filter(Boolean);
  const orbitR = 4.6;
  const ringPts = [];
  for (let i = 0; i < 128; i++) {
    const a = (i / 128) * Math.PI * 2;
    ringPts.push(Math.cos(a) * orbitR, 0, Math.sin(a) * orbitR);
  }
  const ring = new LineLoop(new BufferGeometry().setAttribute("position", new BufferAttribute(new Float32Array(ringPts), 3)),
    new LineBasicMaterial({ color: TEAL, transparent: true, opacity: 0.25, blending: AdditiveBlending }));
  const orbit = new Group();
  orbit.rotation.x = 0.42;
  orbit.add(ring);
  scene.add(orbit);
  names.forEach((name, i) => {
    const a = (i / names.length) * Math.PI * 2;
    const node = new Group();
    node.position.set(Math.cos(a) * orbitR, 0, Math.sin(a) * orbitR);
    const color = i === 2 ? AMBER : TEAL;        // the approval step is yours: amber
    node.add(new Mesh(new SphereGeometry(0.16, 16, 16), new MeshBasicMaterial({ color })));
    node.add(new Points(new BufferGeometry().setAttribute("position", new BufferAttribute(new Float32Array(3), 3)),
      pointsMat(color, 1.6, 0.7)));
    orbit.add(node);
    stages.push({ node, angle: a, name });
  });
  // data pulses running along the ring from stage to stage
  for (let k = 0; k < (small ? 6 : 12); k++) {
    const p = new Points(new BufferGeometry().setAttribute("position", new BufferAttribute(new Float32Array(3), 3)),
      pointsMat(k % 3 ? TEAL : VIOLET, 0.55, 0.95));
    orbit.add(p);
    pulses.push({ p, a: Math.random() * Math.PI * 2, v: 0.25 + Math.random() * 0.35 });
  }
  stages.orbit = orbit;
  stages.r = orbitR;
}

// ------------------------------------------------------------------ layout: where the core sits
function layout() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  // visible half-width at the core's depth: everything must fit inside it on a phone
  const halfH = Math.tan((camera.fov * Math.PI) / 360) * camera.position.z;
  const halfW = halfH * camera.aspect;
  const portrait = h > w;
  const y = mode === "dash" ? (portrait ? halfH * 0.5 : 0.6) : (portrait ? halfH * 0.28 : 0);
  const x = mode === "dash" && !portrait ? Math.min(4.5, halfW * 0.45) : 0;
  core.position.set(x, y, 0);
  const coreFit = portrait ? Math.min(1, (halfW * 0.82) / (R * 1.25)) : 1;
  core.scale.setScalar(coreFit);
  if (stages.orbit) {
    stages.orbit.position.set(x, y, 0);
    stages.orbit.scale.setScalar(portrait ? Math.min(1, (halfW * 0.9) / stages.r) : 1);
  }
}
addEventListener("resize", layout);
layout();

// ------------------------------------------------------------------ input: gentle parallax
const look = { x: 0, y: 0, tx: 0, ty: 0 };
addEventListener("pointermove", (e) => {
  look.tx = (e.clientX / innerWidth - 0.5) * 0.6;
  look.ty = (e.clientY / innerHeight - 0.5) * 0.4;
}, { passive: true });

// burst when the login form submits
let burst = 0;
document.querySelector("form[data-burst]")?.addEventListener("submit", () => { burst = 1; });

// ------------------------------------------------------------------ loop
let running = !document.hidden, last = performance.now(), t = 0;
const tmp = new Vector3();
function frame(now) {
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  t += dt;
  burst = Math.max(0, burst - dt * 1.2);

  // breathing, rippling point sphere
  for (let i = 0; i < N; i++) {
    const bx = base[i * 3], by = base[i * 3 + 1], bz = base[i * 3 + 2];
    const wave = 1 + 0.06 * Math.sin(t * 1.6 + by * 6 + bx * 3) + 0.03 * Math.sin(t * 2.3 + bz * 9) + burst * 0.5;
    corePos[i * 3] = bx * wave; corePos[i * 3 + 1] = by * wave; corePos[i * 3 + 2] = bz * wave;
  }
  coreGeo.attributes.position.needsUpdate = true;
  corePoints.rotation.y = t * 0.12;
  shell.rotation.set(t * 0.21, t * 0.17, 0);
  shell2.rotation.set(-t * 0.08, -t * 0.11, t * 0.05);
  const beat = 1 + 0.12 * Math.pow(Math.max(0, Math.sin(t * 2.4)), 8) + burst;
  heart.scale.setScalar(beat);
  halo.material.opacity = 0.35 + 0.25 * (beat - 1) * 4;

  if (stages.orbit) {
    stages.orbit.rotation.y = t * 0.15;
    stages.forEach((s, i) => s.node.children[0].scale.setScalar(1 + 0.25 * Math.sin(t * 2 + i)));
    pulses.forEach((q) => {
      q.a += q.v * dt;
      tmp.set(Math.cos(q.a) * stages.r, 0, Math.sin(q.a) * stages.r);
      q.p.geometry.attributes.position.array.set([tmp.x, tmp.y, tmp.z]);
      q.p.geometry.attributes.position.needsUpdate = true;
    });
  }

  stars.rotation.y = t * 0.01;
  look.x += (look.tx - look.x) * 0.04;
  look.y += (look.ty - look.y) * 0.04;
  camera.position.x = look.x * 3;
  camera.position.y = -look.y * 2;
  camera.lookAt(0, 0, 0);

  renderer.render(scene, camera);
  if (running && !reduced) requestAnimationFrame(frame);
}
document.addEventListener("visibilitychange", () => {
  running = !document.hidden;
  if (running && !reduced) { last = performance.now(); requestAnimationFrame(frame); }
});
requestAnimationFrame(frame);   // with reduced motion: one still frame
document.documentElement.classList.add("webgl");
