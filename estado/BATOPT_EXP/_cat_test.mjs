import { metrics } from '../../taller/10_Frontend/gateway/catalog.mjs';
const m = metrics('parent');
for (const it of m.items || []) {
  if (['capabilities','criteria','debts','faro'].includes(it.id)) console.log(it.id, it.display, JSON.stringify(it.check));
}
