function depsOf(id, links) {
  const salientesDe = new Map(); const entrantesDe = new Map();
  const push = (m, k, v) => { if (!m.has(k)) m.set(k, []); m.get(k).push(v); };
  for (const l of links || []) {
    push(salientesDe, l.source, l.target);
    push(entrantesDe, l.target, l.source);
  }
  const salientes = (links || []).filter((l) => l.source === id);
  const entrantes = (links || []).filter((l) => l.target === id);
  const vistos = new Set([id]); const cola = [[id, 0]]; const transitivos = [];
  while (cola.length) {
    const [act, nivel] = cola.shift();
    for (const o of entrantesDe.get(act) || []) {
      if (!vistos.has(o)) { vistos.add(o); transitivos.push({ nodo: o, nivel: nivel + 1 }); cola.push([o, nivel + 1]); }
    }
  }
  const horiz = new Map();
  const addH = (n, via) => { if (n !== id) { if (!horiz.has(n)) horiz.set(n, new Set()); horiz.get(n).add(via); } };
  for (const l of salientes) for (const o of entrantesDe.get(l.target) || []) addH(o, `co-depende de ${l.target}`);
  for (const l of entrantes) for (const d of salientesDe.get(l.source) || []) addH(d, `comparte dependiente ${l.source}`);
  return {
    salientes, entrantes, transitivos,
    horizontales: [...horiz.entries()].map(([nodo, via]) => ({ nodo, via: [...via] })),
  };
}

import { readFileSync } from 'fs';
const g = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const d = depsOf('tgd_battery.py', g.links || []);
console.log(JSON.stringify({
  sal: d.salientes.map(e=>e.target).sort(),
  ent: d.entrantes.map(e=>e.source).sort(),
  n_trans: d.transitivos.length, n_horiz: d.horizontales.length,
}));
