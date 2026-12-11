import { collectSession } from '../../taller/10_Frontend/gateway/session.mjs';
const s = collectSession('parent', { limit: 600 });
console.log("ETAPAS", JSON.stringify((s.flow.stages||[]).map(x=>[x.id,x.count,x.color])));
console.log("METRICAS con fuente:", (s.metrics||[]).filter(m=>m.source).length, "/", (s.metrics||[]).length);
console.log("checks_red:", JSON.stringify((s.metrics||[]).find(m=>m.id==='checks_red')));
