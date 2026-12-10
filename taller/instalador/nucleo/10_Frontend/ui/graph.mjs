// TGD · graph.mjs — grafo force-directed 2D/3D nativo (Canvas 2D, sin dependencias).
// La simulación usa una rejilla espacial; el render es por profundidad. Si el
// equipo no sostiene 3D, el llamador degrada a 2D con una medida, no con fe.

const TAU = Math.PI * 2;
const EDGE_COLOR = {
  usa: 'rgba(127, 212, 214, 0.30)',
  autoriza: 'rgba(230, 180, 90, 0.34)',
  deriva: 'rgba(160, 170, 185, 0.16)',
  valida: 'rgba(120, 200, 150, 0.26)',
  afecta: 'rgba(220, 110, 100, 0.26)',
  implementa: 'rgba(180, 150, 220, 0.26)',
};
const CLUSTER_COLOR = {
  motor: '#7fd4d6',
  registros: '#e6b45a',
  autoridad: '#b496dc',
  procesos: '#78c896',
  promo_hub: '#dc6e64',
  frontera: '#d7dce5',
  dominio: '#9aa3b2',
};

function hash01(s) {
  let h = 2166136261;
  for (let i = 0; i < s.length; i += 1) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  return ((h >>> 0) % 100000) / 100000;
}

export class ForceGraph {
  constructor(canvas, opts = {}) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d', { alpha: true, desynchronized: true });
    this.onSelect = opts.onSelect || (() => {});
    this.onFps = opts.onFps || (() => {});
    this.onDegrade = opts.onDegrade || (() => {});
    this.mode = opts.mode === '2d' ? '2d' : '3d';
    this.motion = opts.motion !== false;
    this.nodes = [];
    this.links = [];
    this.byId = new Map();
    this.adj = new Map();
    this.selected = null;
    this.hover = null;
    this.query = '';
    this.kindFilter = new Set();
    this.minDegree = 0;
    this.alpha = 1;
    this.iter = 0;
    this.warm = false;
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.w = 1; this.h = 1;
    this.camera = { yaw: 0.5, pitch: -0.25, zoom: 1, panX: 0, panY: 0, dist: 1500 };
    this.drag = null;
    this.fps = 0; this._fpsT = 0; this._frames = 0; this._last = 0;
    this._degradeFrom = 0; this._degraded = false;
    this._raf = null; this._resize = null; this._running = false;
    this._bind();
    this.resize();
  }

  setData(nodes, links) {
    this.nodes = (nodes || []).map((n, i) => ({ ...n, _i: i }));
    this.byId = new Map(this.nodes.map((n) => [n.id, n]));
    this.links = (links || []).filter((l) => this.byId.has(l.source) && this.byId.has(l.target));
    this.adj = new Map(this.nodes.map((n) => [n.id, []]));
    for (const l of this.links) {
      const a = this.byId.get(l.source); const b = this.byId.get(l.target);
      a.degree = (a.degree || 0) + 1; b.degree = (b.degree || 0) + 1;
      this.adj.get(l.source).push(l); this.adj.get(l.target).push(l);
    }
    this._seed();
    this.alpha = 1; this.iter = 0; this.warm = false;
    this._running = true;
    this._loop();
  }

  _seed() {
    const n = this.nodes.length;
    const golden = Math.PI * (3 - Math.sqrt(5));
    for (let i = 0; i < n; i += 1) {
      const node = this.nodes[i];
      const r = hash01(node.id + ':r');
      const th = hash01(node.id + ':t') * TAU;
      const phi = Math.acos(1 - 2 * ((i + 0.5) / n));
      const rad = 260 + 520 * Math.sqrt(r);
      if (this.mode === '3d') {
        node.x = rad * Math.sin(phi) * Math.cos(th + i * golden);
        node.y = rad * Math.cos(phi) * 0.72;
        node.z = rad * Math.sin(phi) * Math.sin(th + i * golden);
      } else {
        const a = i * golden; const rr = 120 + 620 * Math.sqrt((i + 0.5) / n);
        node.x = Math.cos(a) * rr;
        node.y = Math.sin(a) * rr * 0.82;
        node.z = 0;
      }
      node.vx = 0; node.vy = 0; node.vz = 0;
      node.r = 2.6 + Math.min(6.2, Math.sqrt(node.degree || 1) * 1.15);
    }
    const keys = [...new Set(this.nodes.map((n) => n.cluster).filter(Boolean))].sort();
    this.clusters = new Map();
    keys.forEach((k, i) => {
      const a = (i / Math.max(1, keys.length)) * TAU;
      const R = 330;
      this.clusters.set(k, {
        x: Math.cos(a) * R,
        y: Math.sin(a) * R * 0.62,
        z: Math.sin(a * 1.7) * R * 0.45,
        n: this.nodes.filter((n) => n.cluster === k).length,
      });
    });
  }

  _bind() {
    this._resize = () => this.resize();
    window.addEventListener('resize', this._resize, { passive: true });
    if (typeof ResizeObserver !== 'undefined') {
      this._ro = new ResizeObserver(() => this.resize());
      this._ro.observe(this.canvas);
    }
    this.canvas.addEventListener('pointerdown', (e) => {
      this.canvas.setPointerCapture(e.pointerId);
      this.drag = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, moved: 0, mode: e.button === 2 ? 'pan' : 'rotate' };
      e.preventDefault();
    });
    this.canvas.addEventListener('pointermove', (e) => {
      if (this.drag) {
        const dx = e.clientX - this.drag.x; const dy = e.clientY - this.drag.y;
        this.drag.x = e.clientX; this.drag.y = e.clientY; this.drag.moved += Math.abs(dx) + Math.abs(dy);
        if (this.mode === '3d' && this.drag.mode === 'rotate') {
          this.camera.yaw += dx * 0.006;
          this.camera.pitch = Math.max(-1.2, Math.min(1.2, this.camera.pitch + dy * 0.005));
        } else {
          this.camera.panX += dx; this.camera.panY += dy;
        }
        this._draw();
      } else {
        const hit = this._pick(e.clientX, e.clientY);
        if (hit !== this.hover) { this.hover = hit; this.canvas.style.cursor = hit ? 'pointer' : 'grab'; this._draw(); }
      }
    });
    const end = (e) => {
      if (!this.drag) return;
      const wasClick = this.drag.moved < 6;
      this.drag = null;
      if (wasClick) {
        const hit = this._pick(e.clientX, e.clientY);
        this.selected = hit;
        this.onSelect(hit, hit ? this.adj.get(hit.id) || [] : []);
        this._draw();
      }
    };
    this.canvas.addEventListener('pointerup', end);
    this.canvas.addEventListener('pointercancel', end);
    this.canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      const f = Math.exp(-e.deltaY * 0.0012);
      this.camera.zoom = Math.max(0.25, Math.min(4.5, this.camera.zoom * f));
      this._draw();
    }, { passive: false });
    this.canvas.addEventListener('contextmenu', (e) => e.preventDefault());
    this.canvas.addEventListener('dblclick', (e) => {
      const hit = this._pick(e.clientX, e.clientY);
      if (hit) this.focus(hit.id);
    });
    this.canvas.addEventListener('keydown', (e) => {
      const step = 0.08;
      if (e.key === 'ArrowLeft') this.camera.yaw -= step;
      else if (e.key === 'ArrowRight') this.camera.yaw += step;
      else if (e.key === 'ArrowUp') this.camera.pitch = Math.max(-1.2, this.camera.pitch - step);
      else if (e.key === 'ArrowDown') this.camera.pitch = Math.min(1.2, this.camera.pitch + step);
      else if (e.key === '+' || e.key === '=') this.camera.zoom = Math.min(4.5, this.camera.zoom * 1.1);
      else if (e.key === '-') this.camera.zoom = Math.max(0.25, this.camera.zoom / 1.1);
      else if (e.key === '0') this.resetView();
      else return;
      e.preventDefault(); this._draw();
    });
  }

  resize() {
    const r = this.canvas.getBoundingClientRect();
    const w = Math.max(1, Math.round(r.width)); const h = Math.max(1, Math.round(r.height));
    if (w === this.w && h === this.h && this.canvas.width) return;
    this.w = w; this.h = h;
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.canvas.width = Math.round(w * this.dpr);
    this.canvas.height = Math.round(h * this.dpr);
    this._draw();
  }

  setMode(mode) {
    if (mode === this.mode) return;
    this.mode = mode;
    for (const n of this.nodes) {
      if (mode === '3d') n.z = (hash01(n.id + ':z') - 0.5) * 700;
      else n.z = 0;
      n.vz = 0;
    }
    this.alpha = Math.max(this.alpha, 0.55); this.warm = false; this._running = true; this._loop();
    this._draw();
  }

  setMotion(on) { this.motion = !!on; }
  setFilter({ query = this.query, kinds = this.kindFilter, minDegree = this.minDegree } = {}) {
    this.query = String(query || '').toLowerCase();
    this.kindFilter = kinds instanceof Set ? kinds : new Set(kinds || []);
    this.minDegree = Number(minDegree) || 0;
    this._draw();
  }

  focus(id) {
    const n = this.byId.get(id);
    if (!n) return;
    this.selected = n;
    this.camera.panX = 0; this.camera.panY = 0;
    this.camera.zoom = Math.max(this.camera.zoom, 1.35);
    this.onSelect(n, this.adj.get(id) || []);
    this._draw();
  }

  screenPosition(id) {
    const p = this.byId.get(id);
    if (!p) return null;
    const q = this._project(p);
    if (!q) return null;
    const r = this.canvas.getBoundingClientRect();
    return { x: r.left + q.x, y: r.top + q.y };
  }

  resetView() {
    this.camera = { yaw: 0.5, pitch: -0.25, zoom: 1, panX: 0, panY: 0, dist: 1500 };
    this._draw();
  }

  _visible(n) {
    if ((n.degree || 0) < this.minDegree) return false;
    if (this.kindFilter.size && !this.kindFilter.has(n.layer) && !this.kindFilter.has(n.kind)) return false;
    if (this.query && !(`${n.id} ${n.label} ${n.kind}`.toLowerCase().includes(this.query))) return false;
    return true;
  }

  _step() {
    const nodes = this.nodes;
    const n = nodes.length;
    if (!n) return;
    const alpha = this.alpha;
    const cell = 42;
    const grid = new Map();
    const key = (x, y, z) => `${Math.floor(x / cell)},${Math.floor(y / cell)},${Math.floor(z / cell)}`;
    for (const p of nodes) {
      p.fx = 0; p.fy = 0; p.fz = 0;
      const k = key(p.x, p.y, p.z);
      let a = grid.get(k); if (!a) { a = []; grid.set(k, a); } a.push(p);
    }
    for (const p of nodes) {
      const cx = Math.floor(p.x / cell); const cy = Math.floor(p.y / cell); const cz = Math.floor(p.z / cell);
      for (let dx = -1; dx <= 1; dx += 1) for (let dy = -1; dy <= 1; dy += 1) for (let dz = -1; dz <= 1; dz += 1) {
        const a = grid.get(`${cx + dx},${cy + dy},${cz + dz}`);
        if (!a) continue;
        for (const q of a) {
          if (q === p) continue;
          let vx = p.x - q.x; let vy = p.y - q.y; let vz = p.z - q.z;
          let d2 = vx * vx + vy * vy + vz * vz;
          if (d2 < 1) { d2 = 1; vx = (hash01(p.id) - 0.5); vy = (hash01(q.id) - 0.5); vz = 0.1; }
          if (d2 > 210 * 210) continue;
          const f = (1400 * alpha) / d2;
          const d = Math.sqrt(d2);
          p.fx += (vx / d) * f; p.fy += (vy / d) * f; p.fz += (vz / d) * f;
        }
      }
    }
    for (const l of this.links) {
      const a = this.byId.get(l.source); const b = this.byId.get(l.target);
      const dx = b.x - a.x; const dy = b.y - a.y; const dz = b.z - a.z;
      const d = Math.max(1, Math.sqrt(dx * dx + dy * dy + dz * dz));
      const target = 92;
      const f = (d - target) * 0.0032 * alpha;
      const ux = dx / d; const uy = dy / d; const uz = dz / d;
      a.fx += ux * f; a.fy += uy * f; a.fz += uz * f;
      b.fx -= ux * f; b.fy -= uy * f; b.fz -= uz * f;
    }
    for (const p of nodes) {
      p.fx += -p.x * 0.00055 * alpha;
      p.fy += -p.y * 0.00055 * alpha;
      p.fz += -p.z * 0.00055 * alpha;
      const c = this.clusters?.get(p.cluster);
      if (c) {
        p.fx += (c.x - p.x) * 0.0011 * alpha;
        p.fy += (c.y - p.y) * 0.0011 * alpha;
        p.fz += (c.z - p.z) * 0.0011 * alpha;
      }
      p.vx = (p.vx + p.fx) * 0.82; p.vy = (p.vy + p.fy) * 0.82; p.vz = (p.vz + p.fz) * 0.82;
      const cap = 28;
      p.vx = Math.max(-cap, Math.min(cap, p.vx));
      p.vy = Math.max(-cap, Math.min(cap, p.vy));
      p.vz = Math.max(-cap, Math.min(cap, p.vz));
      p.x += p.vx; p.y += p.vy; p.z += p.vz;
    }
    this.alpha *= 0.972;
    this.iter += 1;
    if (this.alpha < 0.02 || this.iter > 420) { this.alpha = 0; this.warm = true; }
  }

  _project(p) {
    let x = p.x; let y = p.y; let z = p.z;
    if (this.mode === '3d') {
      const cy = Math.cos(this.camera.yaw); const sy = Math.sin(this.camera.yaw);
      const cp = Math.cos(this.camera.pitch); const sp = Math.sin(this.camera.pitch);
      const x1 = x * cy - z * sy; const z1 = x * sy + z * cy;
      const y1 = y * cp - z1 * sp; const z2 = y * sp + z1 * cp;
      x = x1; y = y1; z = z2;
      const fov = 900; const d = this.camera.dist + z;
      if (d < 80) return null;
      const s = (fov / d) * this.camera.zoom;
      return { x: this.w / 2 + x * s + this.camera.panX, y: this.h / 2 + y * s + this.camera.panY, s, z, depth: d };
    }
    const s = this.camera.zoom;
    return { x: this.w / 2 + x * s + this.camera.panX, y: this.h / 2 + y * s + this.camera.panY, s, z: 0, depth: 1 };
  }

  _draw() {
    const ctx = this.ctx;
    const dpr = this.dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, this.w, this.h);
    if (!this.nodes.length) return;
    const pts = new Map();
    for (const p of this.nodes) pts.set(p.id, this._project(p));
    const visible = this.links.filter((l) => this._visible(this.byId.get(l.source)) && this._visible(this.byId.get(l.target)));
    // Hit-test de aristas: se guardan los segmentos ya proyectados, sin
    // recalcular el layout ni inventar relieve.
    this._edgeHits = visible.map((l) => ({ link: l, a: pts.get(l.source), b: pts.get(l.target) })).filter((x) => x.a && x.b);
    const stride = this.fps && this.fps < 30 ? 2 : 1;
    ctx.lineWidth = 1;
    for (let i = 0; i < visible.length; i += stride) {
      const l = visible[i]; const a = pts.get(l.source); const b = pts.get(l.target);
      if (!a || !b) continue;
      if (a.x < -50 || a.y < -50 || a.x > this.w + 50 || a.y > this.h + 50) continue;
      if (b.x < -50 || b.y < -50 || b.x > this.w + 50 || b.y > this.h + 50) continue;
      ctx.strokeStyle = EDGE_COLOR[l.type] || 'rgba(160,170,185,0.18)';
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
    const arr = this.nodes.map((p) => ({ p, q: pts.get(p.id) })).filter((x) => x.q);
    arr.sort((a, b) => (this.mode === '3d' ? b.q.z - a.q.z : 0));
    if (this.clusters) {
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = '600 10px "Cascadia Mono", ui-monospace, monospace';
      for (const [k, c] of this.clusters) {
        if (c.n < 3) continue;
        const q = this._project({ x: c.x, y: c.y, z: c.z });
        if (!q || q.x < 0 || q.y < 0 || q.x > this.w || q.y > this.h) continue;
        ctx.fillStyle = 'rgba(205, 214, 228, 0.20)';
        ctx.fillText(k.toUpperCase(), q.x, q.y);
      }
    }
    const showLabels = this.camera.zoom > 0.55 || this.selected || this.hover;
    const top = new Set([...this.nodes]
      .filter((n) => (n.degree || 0) >= 7)
      .sort((a, b) => (b.degree || 0) - (a.degree || 0))
      .slice(0, this.w > 900 ? 12 : 8)
      .map((n) => n.id));
    const placed = [];
    for (const { p, q } of arr) {
      if (!this._visible(p)) continue;
      if (q.x < -30 || q.y < -30 || q.x > this.w + 30 || q.y > this.h + 30) continue;
      const base = p.r * (this.mode === '3d' ? Math.max(0.45, Math.min(1.8, q.s * 1.15)) : 1);
      const isSel = this.selected?.id === p.id;
      const isHov = this.hover?.id === p.id;
      const peripheral = (p.degree || 0) <= 1 && !isSel && !isHov;
      ctx.beginPath();
      ctx.arc(q.x, q.y, Math.max(1.2, peripheral ? base * 0.72 : base), 0, TAU);
      ctx.fillStyle = isSel ? '#e6b45a' : (CLUSTER_COLOR[p.cluster] || '#c9ced8');
      ctx.globalAlpha = peripheral ? 0.30 : (this.mode === '3d' ? Math.max(0.35, Math.min(1, 1.7 - q.depth / 1800)) : 0.95);
      ctx.fill();
      ctx.globalAlpha = 1;
      if (isSel || isHov) {
        ctx.beginPath(); ctx.arc(q.x, q.y, Math.max(3, base) + 3.5, 0, TAU);
        ctx.strokeStyle = isSel ? '#e6b45a' : '#7fd4d6'; ctx.lineWidth = 1.5; ctx.stroke();
      }
      if (showLabels && (isSel || isHov || top.has(p.id))) {
        const label = p.label.length > 34 ? `${p.label.slice(0, 33)}…` : p.label;
        ctx.font = `${isSel || isHov ? 600 : 400} ${isSel ? 12 : 10.5}px "Cascadia Mono", ui-monospace, monospace`;
        ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
        const tw = ctx.measureText(label).width;
        const lx = q.x + base + 4; const ly = q.y - 7; const bw = tw + 6; const bh = 14;
        const collide = placed.some((b) => !(lx + bw < b.x || lx > b.x + b.w || ly + bh < b.y || ly > b.y + b.h));
        if (collide && !isSel && !isHov) continue;
        placed.push({ x: lx, y: ly, w: bw, h: bh });
        ctx.fillStyle = 'rgba(12, 15, 20, 0.78)';
        ctx.fillRect(lx, ly, bw, bh);
        ctx.fillStyle = isSel ? '#f2e6c8' : 'rgba(225, 230, 238, 0.88)';
        ctx.fillText(label, lx + 3, q.y + 0.5);
      }
    }
    this._points = arr.map(({ p, q }) => ({ id: p.id, x: q.x, y: q.y, r: Math.max(3, p.r) }));
  }

  _pick(cx, cy) {
    const r = this.canvas.getBoundingClientRect();
    const x = cx - r.left; const y = cy - r.top;
    let best = null; let bd = 18 * 18;
    for (const p of this._points || []) {
      const d = (p.x - x) ** 2 + (p.y - y) ** 2;
      if (d < bd) { bd = d; best = this.byId.get(p.id); }
    }
    if (!best) {
      let ed = 6 * 6;
      for (const { link, a, b } of this._edgeHits || []) {
        const vx = b.x - a.x; const vy = b.y - a.y;
        const len = vx * vx + vy * vy;
        let t = len ? ((x - a.x) * vx + (y - a.y) * vy) / len : 0;
        t = Math.max(0, Math.min(1, t));
        const px = a.x + t * vx; const py = a.y + t * vy;
        const d = (px - x) ** 2 + (py - y) ** 2;
        if (d < ed) {
          ed = d;
          best = { kind: 'edge', id: `${link.source}|${link.target}|${link.type}`,
            source: link.source, target: link.target, type: link.type,
            label: link.label || null, composicion: link.composicion || 'sin composición declarada',
            sha256: null, fecha: null, enlace: link.enlace || null };
        }
      }
    }
    return best;
  }

  _loop() {
    if (!this._running) return;
    if (this._raf) cancelAnimationFrame(this._raf);
    let last = performance.now();
    const tick = (t) => {
      const dt = Math.min(50, t - last); last = t;
      if (!this.warm) {
        const steps = this.nodes.length > 900 ? 2 : 3;
        for (let i = 0; i < steps; i += 1) if (this.alpha > 0) this._step();
        if (this.alpha === 0) this.warm = true;
      }
      if (this.mode === '3d' && this.motion && !this.drag && !this.warm) this.camera.yaw += 0.00035 * (dt / 16);
      if (this.mode === '3d' && !this.motion && !this.warm) { /* congelado */ }
      this._draw();
      this._frames += 1; this._fpsT += dt;
      if (this._fpsT >= 500) {
        const fps = Math.round((this._frames * 1000) / this._fpsT);
        this.fps = Math.round(this.fps ? this.fps * 0.55 + fps * 0.45 : fps);
        window.__TGD_FPS__ = this.fps;
        const samples = window.__TGD_FPS_SAMPLES__;
        if (Array.isArray(samples)) { samples.push(this.fps); if (samples.length > 120) samples.shift(); }
        this.onFps(this.fps);
        this._fpsT = 0; this._frames = 0;
        if (this.mode === '3d' && this.warm && !this._degraded && this.fps && this.fps < 24) {
          this._degradeFrom += 1;
          if (this._degradeFrom >= 2) { this._degraded = true; this.onDegrade(this.fps); }
        } else if (this.fps >= 28) this._degradeFrom = 0;
      }
      if (this.warm && !this.motion && this.mode === '3d') { this._running = false; this._raf = null; return; }
      this._raf = requestAnimationFrame(tick);
    };
    this._raf = requestAnimationFrame(tick);
  }

  stats() {
    return { nodes: this.nodes.length, links: this.links.length, fps: this.fps, mode: this.mode, warm: this.warm, alpha: Number(this.alpha.toFixed(3)) };
  }

  destroy() {
    this._running = false;
    if (this._raf) cancelAnimationFrame(this._raf);
    window.removeEventListener('resize', this._resize);
    if (this._ro) this._ro.disconnect();
    this.ctx.clearRect(0, 0, this.w, this.h);
  }
}
