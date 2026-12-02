// Robot Hand — CAD viewer. Loads the Prototype C assembly and articulates it
// on the joint hinges measured from the real geometry.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import GLB_B64 from '../assets/hand_glb.js';

const FINGERS = ['thumb','index','middle','ring','pinky'];
const MAXDEG  = { thumb:[42,46,34], other:[78,92,62] };

let assetsPromise = null;
function loadAssets(base) {
  if (!assetsPromise) {
    const bin = Uint8Array.from(atob(GLB_B64), c => c.charCodeAt(0));
    assetsPromise = Promise.all([
      new Promise((res, rej) => new GLTFLoader().parse(bin.buffer, '', res, rej)),
      fetch(base + 'rig.json').then(r => r.json())
    ]);
  }
  return assetsPromise;
}

export async function createHandView(canvas, opts = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias:true, alpha:true });
  renderer.setClearColor(0x000000, 0);   // the page's own backdrop shows through
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();

  // Studio environment, generated in code. No HDR file, no network.
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.035).texture;

  const camera = new THREE.PerspectiveCamera(34, 1, 1, 6000);
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true; controls.dampingFactor = 0.08;
  controls.enablePan = false; controls.maxPolarAngle = Math.PI * 0.92;

  // Key light for a crisp highlight on top of the environment fill.
  const key = new THREE.DirectionalLight(0xffffff, 1.9);
  key.position.set(-120, 180, 190); scene.add(key);
  const fill = new THREE.DirectionalLight(0xFFFFFF, 0.6);
  fill.position.set(150, 40, 70); scene.add(fill);
  const rim = new THREE.DirectionalLight(opts.accent ?? 0xA46BFF, opts.rim ?? 1.0);   // coloured edge light from behind
  rim.position.set(90, 20, -170); scene.add(rim);

  const matShell = new THREE.MeshPhysicalMaterial({
    color: 0xF4F5F7, roughness: 0.34, metalness: 0.0,
    clearcoat: 0.85, clearcoatRoughness: 0.22,  // glossy studio finish
    envMapIntensity: 0.95
  });
  const matDark = new THREE.MeshPhysicalMaterial({
    color: 0x2E2A3A, roughness: 0.40, metalness: 0.25, clearcoat: 0.6, envMapIntensity: 0.9
  });
  const matMetal = new THREE.MeshStandardMaterial({
    color: 0xB9B7C2, roughness: 0.22, metalness: 0.95, envMapIntensity: 1.0
  });
  const matGhost = new THREE.MeshStandardMaterial({
    color: opts.accent ?? 0xA46BFF, roughness: 0.35, metalness: 0,
    transparent: true, opacity: 0.40, depthWrite: false
  });

  const base = (opts.assetBase ?? './assets/').replace(/\/?$/, '/');
  const [gltf, rig] = await loadAssets(base);

  const src = new Map();
  gltf.scene.traverse(o => { if (o.isMesh) { o.geometry.computeVertexNormals(); src.set(o.name, o); } });

  const V = a => new THREE.Vector3(a[0], a[1], a[2]);
  const DOWN = new THREE.Vector3(0, 0, -1);   // palm side, after the Z-up to Y-up convert

  // Build one articulated hand. ghost = translucent commanded copy.
  function build(ghost) {
    const root = new THREE.Group();
    const joints = {};

    const pick = name => ghost ? matGhost
      : /drum|STS3215|clamp/.test(name) ? matMetal
      : /_[0-5]$/.test(name) || /shell|plate|cover|Wrist/.test(name) ? matShell
      : matDark;

    const clone = name => {
      const o = src.get(name); if (!o) return null;
      const m = new THREE.Mesh(o.geometry, pick(name));
      m.name = name; return m;
    };

    // Only the fingers move, so only the fingers get a ghost. Drawing the
    // static palm and wrist in the ghost just tints the real body.
    if (!ghost) for (const n of rig.static) { const m = clone(n); if (m) root.add(m); }

    for (const f of FINGERS) {
      const spec = rig.fingers[f];
      const J = spec.joints.map(V);
      const axes = J.map((j, i) => {
        const next = J[i + 1] ?? j.clone().add(J[i].clone().sub(J[i - 1] ?? J[0]));
        let d = next.clone().sub(j);
        if (d.lengthSq() < 1e-6) d = new THREE.Vector3(0, 1, 0);
        return d.normalize().cross(DOWN).normalize();
      });

      let parent = root, prev = new THREE.Vector3();
      const chain = [];
      for (let k = 0; k < 3; k++) {
        const piv = new THREE.Group();
        piv.position.copy(J[k]).sub(prev);
        parent.add(piv);
        for (const nm of spec.parts[k]) {
          const m = clone(nm);
          if (m) { m.position.copy(J[k]).negate(); piv.add(m); }
        }
        chain.push({ piv, axis: axes[k] });
        parent = piv; prev = J[k];
      }
      joints[f] = chain;
    }
    return { root, joints };
  }

  const real  = build(false);
  const ghost = build(true);
  const stage = new THREE.Group();
  if (opts.mirror) stage.scale.x = -1;
  stage.add(real.root, ghost.root);
  scene.add(stage);

  const q = new THREE.Quaternion();
  function pose(h, vals) {
    FINGERS.forEach((f, i) => {
      const c = THREE.MathUtils.clamp(vals[i] ?? 0, 0, 1);
      const mx = f === 'thumb' ? MAXDEG.thumb : MAXDEG.other;
      h.joints[f].forEach((j, k) => {
        q.setFromAxisAngle(j.axis, THREE.MathUtils.degToRad(c * mx[k]));
        j.piv.quaternion.copy(q);
      });
    });
  }

  // Frame on the hand at a mid curl, so neither the open hand nor a fist
  // sits awkwardly in the frame.
  pose(real, [0.3,0.3,0.3,0.3,0.3]); stage.updateMatrixWorld(true);
  const hb = new THREE.Box3();
  real.root.traverse(o => { if (o.isMesh && /hand_|Wrist/.test(o.name)) hb.expandByObject(o); });
  const FOCUS = hb.getCenter(new THREE.Vector3());
  const RADIUS = hb.getSize(new THREE.Vector3()).length() * 0.46;
  const VIEW = new THREE.Vector3(opts.mirror ? -0.26 : 0.26, 0.10, 1).normalize();

  let framed = false;
  function refit(force) {
    const hv = camera.fov * Math.PI / 360;
    const hh = Math.atan(Math.tan(hv) * camera.aspect);
    const dist = RADIUS / Math.sin(Math.min(hv, hh)) * 1.08;
    let dir;
    if (force) dir = VIEW.clone();
    else {
      dir = camera.position.clone().sub(controls.target);
      if (dir.lengthSq() < 1e-6) dir.copy(VIEW);
      dir.normalize();
    }
    controls.target.copy(FOCUS);
    camera.position.copy(FOCUS).addScaledVector(dir, dist);
    camera.near = Math.max(1, dist / 80); camera.far = dist * 12;
    camera.updateProjectionMatrix();
    controls.minDistance = dist * 0.45; controls.maxDistance = dist * 3.0;
  }

  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    const px = renderer.getPixelRatio();
    if (Math.abs(canvas.width - w * px) > 1 || Math.abs(canvas.height - h * px) > 1) {
      renderer.setSize(w, h, false);
      camera.aspect = w / h; camera.updateProjectionMatrix();
      refit(!framed); framed = true;
    }
  }
  new ResizeObserver(resize).observe(canvas.parentElement || canvas);
  resize(); if (!framed) { refit(true); framed = true; }

  return {
    update(actual, commanded) {
      pose(real, actual);
      pose(ghost, commanded);
      // A ghost sitting exactly on the real finger would just tint it, so show
      // each finger's ghost only once that finger actually diverges.
      FINGERS.forEach((f, i) => {
        const gap = Math.abs((commanded[i] ?? 0) - (actual[i] ?? 0));
        ghost.joints[f][0].piv.visible = gap > 0.03;
      });
      resize(); controls.update();
      renderer.render(scene, camera);
    },
    resetView() { refit(true); },
    setLook({ ghost, rimColor, rimStrength }) {
      if (ghost != null) matGhost.color.set(ghost);
      if (rimColor != null) rim.color.set(rimColor);
      if (rimStrength != null) rim.intensity = rimStrength;
    }
  };
}
