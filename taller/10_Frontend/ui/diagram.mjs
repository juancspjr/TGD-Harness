// TGD · ui/diagram.mjs — layout jerárquico dirigido (Sugiyama简化: capas +
// barycenter) y métricas de legibilidad. Puro, sin DOM, para UI y medición.
const NODE_W = 156;
const NODE_H = 38;
const GAP_X = 76;
const GAP_Y = 22;

function incoming(nodes, edges) {
  const m = new Map(nodes.map((n) => [n.id, 0]));
  for (const e of edges) if (m.has(e.target) && m.has(e.source)) m.set(e.target, m.get(e.target) + 1);
  return m;
}

function assignLayers(nodes, edges) {
  const ids = new Set(nodes.map((n) => n.id));
  const es = edges.filter((e) => ids.has(e.source) && ids.has(e.target) && e.source !== e.target);
  const indeg = incoming(nodes, es);
  const layer = new Map(nodes.map((n) => [n.id, 0]));
  const q = nodes.filter((n) => (indeg.get(n.id) || 0) === 0).map((n) => n.id);
  const seen = new Set();
  let guard = 0;
  while (q.length && guard < nodes.length * 4) {
    const id = q.shift(); seen.add(id); guard += 1;
    for (const e of es.filter((x) => x.source === id)) {
      layer.set(e.target, Math.max(layer.get(e.target) || 0, (layer.get(id) || 0) + 1));
      indeg.set(e.target, (indeg.get(e.target) || 1) - 1);
      if (indeg.get(e.target) === 0) q.push(e.target);
    }
  }
  // Nodos en ciclos o sin orden topológico: una capa después de sus predecesores.
  for (const n of nodes) {
    if (seen.has(n.id)) continue;
    const preds = es.filter((e) => e.target === n.id).map((e) => layer.get(e.source) || 0);
    layer.set(n.id, preds.length ? Math.max(...preds) + 1 : 0);
  }
  return { layer, edges: es };
}

function groupByLayer(nodes, layer) {
  const m = new Map();
  for (const n of nodes) {
    const l = layer.get(n.id) || 0;
    if (!m.has(l)) m.set(l, []);
    m.get(l).push(n);
  }
  return [...m.entries()].sort((a, b) => a[0] - b[0]).map(([l, ns]) => ({ layer: l, nodes: ns }));
}

function orderLayers(layers, edges, mode) {
  if (mode === 'input') {
    for (const l of layers) l.nodes.sort((a, b) => String(a.id).localeCompare(String(b.id)));
    return;
  }
  // Orden inicial estable y 4 barridos de barycenter (arriba→abajo y abajo→arriba).
  for (const l of layers) l.nodes.sort((a, b) => String(a.id).localeCompare(String(b.id)));
  const pos = () => {
    const p = new Map();
    for (const l of layers) l.nodes.forEach((n, i) => p.set(n.id, i));
    return p;
  };
  for (let sweep = 0; sweep < 4; sweep += 1) {
    const p = pos();
    const down = sweep % 2 === 0;
    const seq = down ? layers.slice(1) : [...layers].reverse().slice(1);
    for (const l of seq) {
      const idx = layers.findIndex((x) => x === l);
      const prev = layers[down ? idx - 1 : idx + 1];
      if (!prev) continue;
      const prevPos = new Map(prev.nodes.map((n, i) => [n.id, i]));
      const score = (n) => {
        const ns = edges.filter((e) => e.source === n.id || e.target === n.id)
          .map((e) => (e.source === n.id ? e.target : e.source))
          .map((id) => prevPos.get(id)).filter((x) => x !== undefined);
        return ns.length ? ns.reduce((a, b) => a + b, 0) / ns.length : p.get(n.id) || 0;
      };
      l.nodes.sort((a, b) => score(a) - score(b) || String(a.id).localeCompare(String(b.id)));
    }
  }
}

function countCrossings(layers, edges) {
  let crossings = 0;
  for (let i = 0; i < layers.length - 1; i += 1) {
    const left = new Map(layers[i].nodes.map((n, j) => [n.id, j]));
    const right = new Map(layers[i + 1].nodes.map((n, j) => [n.id, j]));
    const es = edges.filter((e) => left.has(e.source) && right.has(e.target));
    for (let a = 0; a < es.length; a += 1) for (let b = a + 1; b < es.length; b += 1) {
      const d1 = left.get(es[a].source) - left.get(es[b].source);
      const d2 = right.get(es[a].target) - right.get(es[b].target);
      if (d1 * d2 < 0) crossings += 1;
    }
  }
  return crossings;
}

function countOverlaps(layers, y) {
  let overlaps = 0;
  for (const l of layers) {
    const ys = l.nodes.map((n) => y.get(n.id)).sort((a, b) => a - b);
    for (let i = 1; i < ys.length; i += 1) if (ys[i] - ys[i - 1] < NODE_H + 4) overlaps += 1;
  }
  return overlaps;
}

function countOverlapsX(layers, x) {
  let overlaps = 0;
  for (const l of layers) {
    const xs = l.nodes.map((n) => x.get(n.id)).sort((a, b) => a - b);
    for (let i = 1; i < xs.length; i += 1) if (xs[i] - xs[i - 1] < NODE_W + 4) overlaps += 1;
  }
  return overlaps;
}

function countOverlaps2D(layers, pos) {
  let overlaps = 0;
  for (const l of layers) {
    for (let i = 0; i < l.nodes.length; i += 1) for (let j = i + 1; j < l.nodes.length; j += 1) {
      const a = pos.get(l.nodes[i].id); const b = pos.get(l.nodes[j].id);
      if (a && b && Math.abs(a.x - b.x) < NODE_W && Math.abs(a.y - b.y) < NODE_H) overlaps += 1;
    }
  }
  return overlaps;
}

export function layoutLayered(nodes, edges, { mode = 'barycenter' } = {}) {
  const { layer, edges: es } = assignLayers(nodes, edges);
  const layers = groupByLayer(nodes, layer);
  orderLayers(layers, es, mode);
  const maxRows = Math.max(...layers.map((l) => l.nodes.length), 1);
  const pos = new Map();
  for (const [li, l] of layers.entries()) {
    const offset = (maxRows - l.nodes.length) * (NODE_H + GAP_Y) / 2;
    l.nodes.forEach((n, i) => {
      pos.set(n.id, { x: 48 + li * (NODE_W + GAP_X) + NODE_W / 2, y: 46 + offset + i * (NODE_H + GAP_Y) + NODE_H / 2, layer: li, row: i });
    });
  }
  const width = 96 + layers.length * (NODE_W + GAP_X);
  const height = 92 + maxRows * (NODE_H + GAP_Y);
  return {
    nodes: nodes.map((n) => ({ ...n, ...pos.get(n.id), w: NODE_W, h: NODE_H })),
    edges: es,
    layers: layers.map((l) => ({ layer: l.layer, nodes: l.nodes.map((n) => n.id) })),
    width: Math.max(width, 720), height: Math.max(height, 420),
    crossings: countCrossings(layers, es),
    overlaps: countOverlaps(layers, new Map([...pos].map(([k, v]) => [k, v.y]))),
    node_h: NODE_H, node_w: NODE_W, mode,
  };
}

export function layoutVertical(nodes, edges, { mode = 'barycenter' } = {}) {
  const { layer, edges: es } = assignLayers(nodes, edges);
  const layers = groupByLayer(nodes, layer);
  orderLayers(layers, es, mode);
  const PER_ROW = 3;
  const pos = new Map();
  let baseY = 46;
  let maxCols = 1;
  for (const l of layers) {
    const rows = Math.ceil(l.nodes.length / PER_ROW);
    l.nodes.forEach((n, i) => {
      const row = Math.floor(i / PER_ROW);
      const col = i % PER_ROW;
      pos.set(n.id, { x: 48 + col * (NODE_W + GAP_X) + NODE_W / 2, y: baseY + row * (NODE_H + GAP_Y) + NODE_H / 2, layer: l.layer, row });
    });
    maxCols = Math.max(maxCols, Math.min(l.nodes.length, PER_ROW));
    baseY += rows * (NODE_H + GAP_Y);
  }
  const width = 96 + maxCols * (NODE_W + GAP_X);
  const height = 92 + (baseY - 46);
  return {
    nodes: nodes.map((n) => ({ ...n, ...pos.get(n.id), w: NODE_W, h: NODE_H })),
    edges: es,
    layers: layers.map((l) => ({ layer: l.layer, nodes: l.nodes.map((n) => n.id) })),
    width: Math.max(width, 560), height: Math.max(height, 360),
    crossings: countCrossings(layers, es),
    overlaps: countOverlaps2D(layers, pos),
    node_h: NODE_H, node_w: NODE_W, mode, direction: 'TB',
  };
}

export function compareLayouts(nodes, edges) {
  const old = layoutLayered(nodes, edges, { mode: 'input' });
  const neo = layoutLayered(nodes, edges, { mode: 'barycenter' });
  return {
    old: { crossings: old.crossings, overlaps: old.overlaps, layers: old.layers.length },
    new: { crossings: neo.crossings, overlaps: neo.overlaps, layers: neo.layers.length },
    improved: neo.crossings < old.crossings || (neo.crossings === old.crossings && neo.overlaps < old.overlaps),
    delta_crossings: old.crossings - neo.crossings,
  };
}
