// TGD · gateway/hierarchy.mjs — construye N0..N3 desde fuentes gobernadas.
import { all, dbAvailable, tableExists } from './db.mjs';
import { buildLevels, checkHierarchy, hierarchyCensus } from '../ui/hierarchy.mjs';
import { compareLayouts } from '../ui/diagram.mjs';

export function hierarchy(scope = 'parent') {
  if (!dbAvailable(scope)) return { ok: false, code: 'DB_NO_DISPONIBLE', levels: [], check: null };
  const processes = tableExists(scope, 'processes')
    ? all(scope, 'SELECT id, parent_id, level, name, description, rol FROM processes ORDER BY level, id') : [];
  const flows = tableExists(scope, 'flows')
    ? all(scope, "SELECT id, nivel, etiqueta, composicion, origen, destino FROM flows WHERE estado='active' ORDER BY nivel, id") : [];
  const dependencies = tableExists(scope, 'dependencies')
    ? all(scope, "SELECT origen, destino, tipo_arista FROM dependencies WHERE COALESCE(estado,'active')='active'") : [];
  const contracts = tableExists(scope, 'contracts')
    ? all(scope, 'SELECT ruta_archivo, simbolos, conexiones, refs_nivel1, hash_codigo FROM contracts ORDER BY ruta_archivo') : [];
  const built = buildLevels({ processes, flows, dependencies, contracts });
  const check = checkHierarchy(built.levels);
  const n1 = built.levels.find((l) => l.id === 'N1');
  const diagram = n1 ? compareLayouts(n1.nodes, n1.edges) : null;
  const l1 = flows.filter((f) => Number(f.nivel) === 1);
  const full = new Map();
  for (const f of l1) {
    full.set(f.origen, { id: f.origen, label: f.origen, kind: 'process' });
    full.set(f.destino, { id: f.destino, label: f.destino, kind: 'process' });
  }
  const fullEdges = l1.map((f) => ({ source: f.origen, target: f.destino, label: f.etiqueta, type: 'flujo' }));
  const diagramFull = compareLayouts([...full.values()], fullEdges);
  return {
    ok: check.ok, scope, check, path: built.path,
    census: hierarchyCensus(built.levels),
    diagram_n1: diagram,
    diagram_full: diagramFull,
    levels: built.levels,
    generated_at: new Date().toISOString(),
  };
}
