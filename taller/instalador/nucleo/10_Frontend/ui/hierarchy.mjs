// TGD · ui/hierarchy.mjs — N0..N3 puro, sin DOM: datos + check monótono.
// N0 agrega por clúster; N1 flujo de procesos núcleo; N2 procesos→módulos;
// N3 módulo→archivo→símbolo. Si el detalle no CRECE, ROJO antes de renderizar.

function parentMap(processes) {
  return new Map((processes || []).map((p) => [p.id, p.parent_id || null]));
}

function topOf(id, parents) {
  let cur = id;
  const seen = new Set();
  while (cur && parents.has(cur) && parents.get(cur) && !seen.has(cur)) {
    seen.add(cur);
    cur = parents.get(cur);
  }
  return cur;
}

function uniq(arr) {
  const m = new Map();
  for (const x of arr) if (x && x.id && !m.has(x.id)) m.set(x.id, x);
  return [...m.values()];
}

function uniqEdges(arr) {
  const m = new Map();
  for (const x of arr) if (x && x.source && x.target) {
    const k = `${x.source}|${x.target}|${x.type || ''}`;
    if (!m.has(k)) m.set(k, x);
  }
  return [...m.values()];
}

function stats(nodes, edges, depth, symbols = 0) {
  const detail = nodes + edges + depth * 100 + symbols;
  return { nodes, edges, depth, symbols, detail };
}

export function buildLevels({ processes = [], flows = [], dependencies = [], contracts = [] } = {}) {
  const procById = new Map(processes.map((p) => [p.id, p]));

  // N0 · clústeres de dominio, no los 26 procesos raíz.
  const clusterOf = (id) => {
    const s = String(id || '');
    if (s.startsWith('P-FRONTEND')) return 'frontend';
    if (/^P[1-9]/.test(s)) return 'nucleo';
    if (/^(P-BODEGA|P-CAJA|p_)/.test(s)) return 'dominio';
    if (/^(D\d|REGISTRO)/.test(s)) return 'registros';
    if (/^E\d/.test(s)) return 'frontera';
    return 'otros';
  };
  const clusterLabel = { nucleo: 'Núcleo P1–P9', frontend: 'Frontend', dominio: 'Dominio', registros: 'Registros', frontera: 'Frontera', otros: 'Otros' };
  const n0Nodes = Object.entries(clusterLabel).map(([id, label]) => ({ id, label, kind: 'cluster', layer: 0 }));
  const agg = new Map();
  for (const f of flows) {
    const a = clusterOf(f.origen); const b = clusterOf(f.destino);
    if (a === b) continue;
    const k = `${a}|${b}`;
    agg.set(k, (agg.get(k) || 0) + 1);
  }
  const n0Edges = [...agg.entries()].map(([k, n]) => {
    const [source, target] = k.split('|');
    return { source, target, label: `${n} flujos`, type: 'flujo', weight: n };
  });
  const N0 = { id: 'N0', label: 'Agregado por clúster de dominio', nodes: n0Nodes, edges: n0Edges, stats: stats(n0Nodes.length, n0Edges.length, 0) };

  // N1 · flujo de procesos núcleo, colapsando registros/entidades intermedias.
  // Agn?stico: el nivel N1 usa los procesos ra?z del dominio, no IDs de TGD.
  const core = new Set(processes.filter((p) => !p.parent_id).map((p) => p.id));
  const l1 = flows.filter((f) => Number(f.nivel) === 1);
  const adj = new Map();
  for (const f of l1) {
    if (!adj.has(f.origen)) adj.set(f.origen, []);
    adj.get(f.origen).push({ to: f.destino, label: f.etiqueta });
  }
  const SHORT = { P1: 'P1 | Gobierno', P2: 'P2 | Compatibilidad', P3: 'P3 | Contratos', P4: 'P4 | Subagentes', P5: 'P5 | Evidencia', P6: 'P6 | Gate', P7: 'P7 | Acta', P8: 'P8 | Juez', P9: 'P9 | README', 'P-FRONTEND': 'FRONT | Superficie' };
  const n1All = processes.filter((p) => core.has(p.id)).map((p) => ({ id: p.id, label: SHORT[p.id] || `${p.id} | ${String(p.name || p.id).replace(/\s*\(.*?\)/, '').slice(0, 18)}`, kind: 'process', layer: 1 }));
  const coreEdges = new Map();
  for (const start of core) {
    const seen = new Set([start]); const q = [{ id: start, via: [] }];
    while (q.length) {
      const cur = q.shift();
      for (const nx of adj.get(cur.id) || []) {
        if (seen.has(nx.to)) continue;
        seen.add(nx.to);
        const via = [...cur.via, nx.label].filter(Boolean);
        if (core.has(nx.to)) {
          const k = `${start}|${nx.to}`;
          if (start !== nx.to && !coreEdges.has(k)) {
            const fvia = via.length > 1 ? null : flows.find((x) => x.origen === start && x.destino === nx.to);
            coreEdges.set(k, {
              source: start, target: nx.to,
              label: via.length > 1 ? `vía ${via.slice(0, 2).join(' · ')}` : (via[0] || 'flujo'),
              type: 'flujo',
              composicion: fvia?.composicion || 'sin composición declarada',
              sha256: null, fecha: null, enlace: fvia ? `flows#${fvia.id}` : null,
            });
          }
        } else q.push({ id: nx.to, via });
      }
    }
  }
  const n1Edges = [...coreEdges.values()];
  const degreeIds = new Set(n1Edges.flatMap((e) => [e.source, e.target]));
  const n1Nodes = degreeIds.size >= N0.nodes.length ? n1All.filter((n) => degreeIds.has(n.id)) : n1All;
  const N1 = { id: 'N1', label: 'Procesos raíz y su flujo', nodes: n1Nodes, edges: n1Edges, stats: stats(n1Nodes.length, n1Edges.length, 1) };

  // N2 · procesos + módulos contratados + decisiones que los autorizan.
  const modules = contracts.map((c) => {
    const p = String(c.ruta_archivo || '');
    const name = p.split('/').pop();
    return { id: `mod:${name}`, label: name, kind: 'module', path: p, refs: c.refs_nivel1 || '', layer: 2 };
  });
  const decs = [];
  for (const c of contracts) {
    for (const d of String(c.refs_nivel1 || '').split(/\s+/).filter(Boolean)) {
      if (/^(ADR|PDR)-/.test(d)) decs.push({ id: d, label: d, kind: 'decision', layer: 2 });
    }
  }
  const impl = dependencies.filter((d) => d.tipo_arista === 'implementa' && d.origen && d.destino)
    .map((d) => ({ source: d.origen, target: `mod:${String(d.destino).split('/').pop()}`, label: 'implementa', type: 'implementa' }));
  const implModules = impl.map((e) => {
    const archivo = e.target.slice(4);
    const contrato = contracts.find((c) => String(c.ruta_archivo || '').split('/').pop() === archivo);
    return { id: e.target, label: archivo, kind: 'module', path: archivo,
      refs: contrato?.refs_nivel1 || '', layer: 2 };
  });
  const parentEdges = processes.filter((p) => p.parent_id).map((p) => ({ source: p.parent_id, target: p.id, label: 'deriva', type: 'deriva' }));
  const modDec = [];
  for (const c of [...contracts, ...implModules]) {
    const m = c.id && c.id.startsWith('mod:') ? c.id
      : `mod:${String(c.ruta_archivo || '').split('/').pop()}`;
    for (const d of String(c.refs_nivel1 || c.refs || '').split(/\s+/).filter(Boolean)) {
      if (/^(ADR|PDR)-/.test(d)) modDec.push({ source: m, target: d, label: 'autoriza', type: 'autoriza' });
    }
  }
  const n2Nodes = uniq([...processes.map((p) => ({ id: p.id, label: p.name || p.id, kind: 'process', layer: 2 })), ...modules, ...implModules, ...decs]);
  const n2Edges = uniqEdges([...parentEdges, ...impl, ...modDec]);
  const N2 = { id: 'N2', label: 'Procesos → módulos → decisión', nodes: n2Nodes, edges: n2Edges, stats: stats(n2Nodes.length, n2Edges.length, 2) };

  // N3 · módulo → archivo → símbolo.
  const n3Nodes = [];
  const n3Edges = [];
  for (const c of contracts) {
    const p = String(c.ruta_archivo || '');
    const name = p.split('/').pop();
    const mid = `mod:${name}`; const fid = `file:${p}`;
    n3Nodes.push({ id: mid, label: name, kind: 'module', layer: 3 });
    n3Nodes.push({ id: fid, label: p, kind: 'file', layer: 3 });
    n3Edges.push({ source: mid, target: fid, label: 'archivo', type: 'archivo' });
    for (const s of String(c.simbolos || '').split(/\s+/).filter(Boolean)) {
      const sid = `sym:${p}#${s}`;
      n3Nodes.push({ id: sid, label: s, kind: 'symbol', layer: 3 });
      n3Edges.push({ source: fid, target: sid, label: 'símbolo', type: 'simbolo' });
    }
  }
  const symbols = n3Nodes.filter((n) => n.kind === 'symbol').length;
  const N3 = { id: 'N3', label: 'Módulo → archivo → símbolo', nodes: uniq(n3Nodes), edges: uniqEdges(n3Edges), stats: stats(uniq(n3Nodes).length, uniqEdges(n3Edges).length, 3, symbols) };

  const levels = [N0, N1, N2, N3];
  const n1 = N1;
  return { levels, path: findPath(n1.edges, 'P1', 'P7') };
}

export function checkHierarchy(levels) {
  const reasons = [];
  for (let i = 1; i < levels.length; i += 1) {
    const a = levels[i - 1]; const b = levels[i];
    if (!(b.stats.nodes > a.stats.nodes)) reasons.push(`${b.id} nodos ${b.stats.nodes} <= ${a.id} ${a.stats.nodes}`);
    if (!(b.stats.depth > a.stats.depth)) reasons.push(`${b.id} profundidad ${b.stats.depth} <= ${a.id} ${a.stats.depth}`);
    if (!(b.stats.detail > a.stats.detail)) reasons.push(`${b.id} detalle ${b.stats.detail} <= ${a.id} ${a.stats.detail}`);
  }
  return {
    ok: reasons.length === 0,
    code: reasons.length ? 'JERARQUIA_DECRECIENTE' : 'JERARQUIA_MONOTONA',
    detail: reasons.length ? reasons.join(' · ') : 'N0 < N1 < N2 < N3 en nodos, profundidad y detalle',
  };
}

export function findPath(edges, from, to) {
  const adj = new Map();
  for (const e of edges) {
    if (!adj.has(e.source)) adj.set(e.source, []);
    adj.get(e.source).push(e.target);
  }
  const q = [[from]]; const seen = new Set([from]);
  while (q.length) {
    const p = q.shift(); const last = p[p.length - 1];
    if (last === to) return p;
    for (const n of adj.get(last) || []) {
      if (!seen.has(n)) { seen.add(n); q.push([...p, n]); }
    }
  }
  return null;
}

export function hierarchyCensus(levels) {
  return levels.map((l) => ({ id: l.id, label: l.label, ...l.stats }));
}
