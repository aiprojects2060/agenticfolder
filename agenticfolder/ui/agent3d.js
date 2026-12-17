// The 3D agent: the AI in the middle, the parts of the folder around it.
// "still" draws one picture only. "calm" is for a computer with the animation effects off: light and colour move, but nothing swings.
// It moves while a person uses the window. After 20 seconds without use it stops, so it uses no power at rest.
(() => {
  const REST = 20000, INK = 0x18233b, AMBER = 0xffab1f;
  // "in": the AI reads this part. "out": the AI writes this part.
  const PARTS = [
    { name: "AGENTS.md", x: 0, y: 1.84, way: "in", color: 0x2f4f8f, icon: "page" },
    { name: "1_sources", x: -1.74, y: 1.0, way: "in", color: 0xffa31a, icon: "layers" },
    { name: "2_knowledge", x: 1.74, y: 1.0, way: "in", color: 0xffa31a, icon: "net" },
    { name: "3_standards", x: -1.74, y: -0.84, way: "in", color: 0xffa31a, icon: "ruler" },
    { name: "4_work", x: 1.74, y: -0.84, way: "out", color: 0xffa31a, icon: "check" },
    { name: "STATE.md", x: 0, y: -1.72, way: "out", color: 0x2f4f8f, icon: "mark" },
  ];
  const ICONS = {
    page(g) { g.strokeRect(34, 22, 60, 84); line(g, [50, 48], [78, 48]); line(g, [50, 64], [78, 64]); line(g, [50, 80], [68, 80]); },
    layers(g) {
      line(g, [64, 24], [106, 46], [64, 68], [22, 46], [64, 24]);
      line(g, [22, 65], [64, 87], [106, 65]); line(g, [22, 84], [64, 106], [106, 84]);
    },
    net(g) {
      const p = [[64, 64], [28, 36], [98, 30], [102, 92], [36, 100]];
      p.slice(1).forEach(q => line(g, p[0], q)); line(g, p[1], p[4]);
      p.forEach(([x, y], i) => { g.beginPath(); g.arc(x, y, i ? 11 : 15, 0, 7); g.fill(); });
    },
    ruler(g) {
      g.save(); g.translate(64, 64); g.rotate(-Math.PI / 4); g.strokeRect(-50, -19, 100, 38);
      [-30, -10, 10, 30].forEach((x, i) => line(g, [x, -19], [x, i % 2 ? 4 : -3])); g.restore();
    },
    check(g) { g.lineWidth = 13; line(g, [26, 68], [53, 94], [104, 36]); },
    mark(g) { line(g, [38, 22], [90, 22], [90, 106], [64, 84], [38, 106], [38, 22]); },
  };
  function line(g, ...p) { g.beginPath(); p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); }

  function canvas(w, h, draw) {
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    draw(c.getContext("2d"), w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    return t;
  }
  function roundSlab(w, h, r, depth) {
    const s = new THREE.Shape(), x = w / 2, y = h / 2;
    s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.quadraticCurveTo(x, -y, x, -y + r); s.lineTo(x, y - r); s.quadraticCurveTo(x, y, x - r, y);
    s.lineTo(-x + r, y); s.quadraticCurveTo(-x, y, -x, y - r); s.lineTo(-x, -y + r); s.quadraticCurveTo(-x, -y, -x + r, -y);
    return new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.03, bevelSegments: 5, curveSegments: 16 });
  }
  // soft lamps that the glass reflects
  function studio(renderer) {
    const s = new THREE.Scene();
    s.add(new THREE.Mesh(new THREE.SphereGeometry(20), new THREE.MeshBasicMaterial({ color: 0xb9cbdc, side: THREE.BackSide })));
    const lamp = (x, y, z, w, h, power) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.1), new THREE.MeshBasicMaterial({ color: new THREE.Color(power, power, power) }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
    };
    lamp(-6, 7, 6, 4, 3, 9); lamp(0, 9, -4, 9, 2, 6); lamp(-8, 0, 2, 1, 6, 4); lamp(9, 2, -1, 1, 8, 6);
    const pm = new THREE.PMREMGenerator(renderer), env = pm.fromScene(s, 0.02).texture;
    pm.dispose();
    return env;
  }

  window.makeAgent = (view, still, calm) => {
    const renderer = new THREE.WebGLRenderer({ canvas: view, antialias: true, powerPreference: "low-power" });
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    renderer.toneMapping = THREE.NeutralToneMapping;
    const scene = new THREE.Scene();
    scene.environment = studio(renderer);
    const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 60);
    camera.position.set(0, 0, 12);

    const glow = (g, x, y, r, color) => {
      const f = g.createRadialGradient(x, y, 0, x, y, r);
      f.addColorStop(0, color); f.addColorStop(1, color.replace(/[\d.]+\)$/, "0)"));
      g.fillStyle = f; g.fillRect(0, 0, 1600, 1000);
    };
    const back = new THREE.Mesh(new THREE.PlaneGeometry(16, 10), new THREE.MeshBasicMaterial({ toneMapped: false, map: canvas(1600, 1000, (g, w, h) => {
      g.fillStyle = "#a6c1db"; g.fillRect(0, 0, w, h);
      glow(g, 250, 120, 560, "rgba(226,238,247,.95)");
      glow(g, 1260, 780, 640, "rgba(74,112,178,.9)");
      glow(g, 1120, 230, 420, "rgba(150,214,214,.95)");
      glow(g, 530, 500, 420, "rgba(240,244,248,.95)");
      const d = g.getImageData(0, 0, w, h); // fine grain, so that the colours show no bands
      for (let i = 0; i < d.data.length; i += 4) { const n = Math.random() * 5 - 2.5; d.data[i] += n; d.data[i + 1] += n; d.data[i + 2] += n; }
      g.putImageData(d, 0, 0);
    }) }));
    back.position.z = -4; scene.add(back);
    const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(-3, 5, 6); scene.add(sun);

    const agent = new THREE.Group(); scene.add(agent);

    // the AI: a dark ball with a net of light on it, in a glass ball
    const core = new THREE.Group(); core.position.y = 0.06; agent.add(core);
    const brain = new THREE.Group(); brain.scale.setScalar(1.18); core.add(brain);
    brain.add(new THREE.Mesh(new THREE.SphereGeometry(0.5, 48, 32), new THREE.MeshPhysicalMaterial({ color: 0x1b2c58, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.2 })));
    const light = new THREE.MeshBasicMaterial({ color: AMBER, toneMapped: false });
    const dots = Array.from({ length: 34 }, (_, i) => {
      const y = 1 - (i + 0.5) / 17, r = Math.sqrt(1 - y * y), a = i * 2.39996;
      return new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r).multiplyScalar(0.525);
    });
    const links = [];
    dots.forEach((p, i) => dots.map((q, j) => [p.distanceTo(q), j]).sort((a, b) => a[0] - b[0]).slice(1, 4).forEach(([, j]) => {
      if (!links.some(([a, b]) => a === j && b === i)) links.push([i, j]);
    }));
    const o = new THREE.Object3D();
    const dotMesh = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), light, dots.length);
    dots.forEach((p, i) => { o.position.copy(p); o.scale.setScalar(i % 4 ? 0.026 : 0.042); o.updateMatrix(); dotMesh.setMatrixAt(i, o.matrix); });
    const linkMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0xc98a2e, toneMapped: false }), links.length);
    links.forEach(([a, b], i) => {
      o.position.copy(dots[a]).add(dots[b]).multiplyScalar(0.5); o.lookAt(dots[b]); o.scale.set(0.009, 0.009, dots[a].distanceTo(dots[b]));
      o.updateMatrix(); linkMesh.setMatrixAt(i, o.matrix);
    });
    brain.add(dotMesh, linkMesh);
    core.add(new THREE.Mesh(new THREE.SphereGeometry(0.84, 96, 64), new THREE.MeshPhysicalMaterial({
      color: 0xffffff, transmission: 1, roughness: 0.02, thickness: 0.25, ior: 1.2, clearcoat: 1, clearcoatRoughness: 0.03, attenuationColor: 0xbcd8f2, attenuationDistance: 2 })));

    // a thin ring that always looks at the camera, so that the edge of the glass is smooth
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.842, 0.009, 8, 128), new THREE.MeshBasicMaterial({ color: 0xf4f9fd, toneMapped: false }));
    core.add(rim);

    // the plate with the name
    const plate = new THREE.Group(); plate.position.set(0, -0.6, 0.72); core.add(plate);
    plate.add(new THREE.Mesh(roundSlab(1.62, 0.3, 0.15, 0.03), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1 })));
    const ink = document.createElement("canvas"); ink.width = 640; ink.height = 120;
    const inkMap = new THREE.CanvasTexture(ink); inkMap.colorSpace = THREE.SRGBColorSpace; inkMap.anisotropy = 8;
    const label = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.3), new THREE.MeshBasicMaterial({ map: inkMap, transparent: true, toneMapped: false }));
    label.position.z = 0.08; plate.add(label);

    // the parts of the folder, each with a line to the AI
    const pale = new THREE.Color(0xffffff), paleIcon = new THREE.Color(0x5a6a88), white = new THREE.Color(0xffffff);
    const shine = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, map: canvas(128, 128, g => {
      const f = g.createLinearGradient(20, 0, 80, 128); f.addColorStop(0, "rgba(255,255,255,.62)"); f.addColorStop(.5, "rgba(255,255,255,.12)"); f.addColorStop(1, "rgba(255,255,255,0)");
      g.fillStyle = f; g.beginPath(); g.roundRect(2, 2, 124, 124, 34); g.fill();
    }) }), shineShape = new THREE.PlaneGeometry(0.63, 0.63);
    const parts = PARTS.map((part, i) => {
      const box = new THREE.Group(); box.position.set(part.x, part.y, 0); agent.add(box);
      const tile = new THREE.Mesh(roundSlab(0.62, 0.62, 0.17, 0.1), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.18, transmission: 1, thickness: 0.3, ior: 1.4, clearcoat: 1, clearcoatRoughness: 0.06 }));
      const icon = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.42), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, map: canvas(128, 128, g => {
        g.strokeStyle = g.fillStyle = "#fff"; g.lineWidth = 9; g.lineJoin = g.lineCap = "round"; ICONS[part.icon](g);
      }) }));
      icon.position.z = 0.15;
      const text = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.22), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, map: canvas(560, 88, (g, w, h) => {
        g.fillStyle = "#18233b"; g.font = '600 52px "Cascadia Mono", Consolas, monospace'; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(part.name, w / 2, h / 2);
      }) }));
      text.position.set(0, -0.49, 0.05); const sheen = new THREE.Mesh(shineShape, shine); sheen.position.z = 0.142;
      box.add(tile, sheen, icon, text);

      const a = new THREE.Vector3(part.x, part.y, -0.05), b = core.position.clone(), way = b.clone().sub(a);
      const from = a.clone().addScaledVector(way, (part.x ? 0.42 : part.y > 0 ? 0.64 : 0.38) / way.length()), to = b.clone().addScaledVector(way, -0.86 / way.length());
      const bend = from.clone().add(to).multiplyScalar(0.5); bend.y += part.x ? 0.12 * Math.sign(part.y) : 0; bend.z += 0.1;
      const curve = new THREE.QuadraticBezierCurve3(to, bend, from);
      agent.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.016, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, toneMapped: false })));
      const wire = new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.024, 8), new THREE.MeshBasicMaterial({ color: 0x2f4f8f, toneMapped: false }));
      agent.add(wire);
      const beads = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), light); agent.add(m); return m; });
      return { ...part, i, box, tile, icon, curve, wire, beads, tint: new THREE.Color(part.color) };
    });

    // each value moves to its goal and then stops
    const now = { turn: 0, lean: 0, size: 1, shake: 0, px: 0, py: 0 }; PARTS.forEach((_, i) => { now["p" + i] = 0; });
    const goal = { ...now }, speed = { turn: 4, lean: 4, size: 5, shake: 9, px: 5, py: 5 };
    let running = false, last = 0, clock = 0.35, awake = 0, timers = [];
    const spot = new THREE.Vector3();

    function place() {
      const wide = view.clientWidth / Math.max(1, view.clientHeight);
      agent.position.set((wide > 1.2 ? -2.02 : 0) + Math.sin(now.shake * 22) * now.shake * 0.12, -0.02, 0);
      agent.rotation.set(now.lean + now.py * 0.1, now.turn + now.px * 0.22, 0);
      agent.scale.setScalar(now.size);
      rim.quaternion.copy(agent.quaternion).invert();
      brain.rotation.set(0.25, clock * 0.35, 0.1);
      for (const p of parts) {
        const on = Math.max(0, Math.min(1, now["p" + p.i])), full = Math.min(1, on * 1.6);
        p.box.position.y = p.y + (calm ? 0 : Math.sin(clock * 0.9 + p.i * 1.7) * 0.025);
        p.box.position.z = calm ? 0 : Math.sin(on * Math.PI) * 0.35;
        p.tile.material.color.copy(pale).lerp(p.tint, on); p.tile.material.transmission = 1 - on * 0.45;
        p.tile.material.emissive.copy(p.tint).multiplyScalar(on * 0.28);
        p.icon.material.color.copy(paleIcon).lerp(white, on);
        p.wire.visible = full > 0.02; p.wire.geometry.setDrawRange(0, Math.floor(40 * full) * 48);
        p.beads.forEach((m, k) => {
          const t = (clock * 0.32 + k * 0.5 + p.i * 0.17) % 1;
          m.visible = on > 0.95; m.position.copy(p.curve.getPoint(p.way === "in" ? 1 - t : t, spot));
          m.scale.setScalar(Math.min(1, Math.sin(t * Math.PI) * 2.5));
        });
      }
    }
    const draw = () => { place(); renderer.render(scene, camera); };
    function frame(t) {
      const dt = Math.min(0.05, (t - last) / 1000 || 0.016); last = t; clock += dt;
      let moving = t < awake;
      for (const k in now) {
        const d = goal[k] - now[k];
        if (Math.abs(d) > 0.0006) { now[k] += d * (1 - Math.exp(-dt * (speed[k] || 6))); moving = true; } else now[k] = goal[k];
      }
      draw();
      if (moving && !document.hidden) requestAnimationFrame(frame); else running = false;
    }
    function go() {
      if (still) { Object.assign(now, goal); draw(); return; }
      awake = performance.now() + REST;
      if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); }
    }
    const pose = {
      open: { turn: 0.16, lean: 0.04, size: 1 },
      busy: { turn: 0.04, lean: 0.06, size: 0.97 },
      done: { turn: 0.16, lean: 0.04, size: 1.02 },
    };
    function resize() {
      const w = view.clientWidth, h = view.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); draw();
    }
    new ResizeObserver(resize).observe(view);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) go(); });

    const api = {
      name(text) {
        const g = ink.getContext("2d"); let t = text.trim(); g.clearRect(0, 0, 640, 120);
        g.fillStyle = t ? "#18233b" : "#566079"; t = t || "AI agent"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = '600 62px Bahnschrift, "Segoe UI", sans-serif';
        if (g.measureText(t).width > 590) { while (t && g.measureText(t + "\u2026").width > 590) t = t.slice(0, -1); t = t.trimEnd() + "\u2026"; }
        g.fillText(t, 320, 64); inkMap.needsUpdate = true; go();
      },
      pose(which) {
        timers.forEach(clearTimeout); timers = [];
        Object.assign(goal, pose[calm ? "open" : which]);
        PARTS.forEach((_, i) => {
          if (which === "open") goal["p" + i] = 0;
          else if (still || which === "done") goal["p" + i] = which === "done" ? 1 : [1, 1, 1, 0.5, 0, 0][i];
          else timers.push(setTimeout(() => { goal["p" + i] = 1; go(); }, i * 190));
        });
        go();
      },
      no() { if (!still && !calm) { now.shake = 1; go(); } },
      look(x, y) { if (!still) { if (!calm) { goal.px = x; goal.py = y; } go(); } },
    };
    if (calm) Object.assign(now, pose.open); else if (!still) { now.turn = -0.6; now.size = 0.8; }
    // draw the lit parts once at the start, so that the first creation does not stop to load them
    const keep = { ...now }; PARTS.forEach((_, i) => { now["p" + i] = 1; }); resize(); draw(); Object.assign(now, keep);
    draw();
    return api;
  };
})();
