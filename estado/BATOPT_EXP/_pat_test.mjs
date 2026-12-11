import { metrics } from '../../taller/10_Frontend/gateway/catalog.mjs';
const m = metrics('parent');
for (const it of m.items || []) {
  if (it.id === 'patrones') console.log('PATRONES', it.display, JSON.stringify(it.check));
}
