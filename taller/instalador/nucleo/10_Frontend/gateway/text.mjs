// TGD · gateway/text.mjs — reparación de mojibake SOLO en presentación.
// No toca la BD ni el artefacto: el texto gobernado sigue igual; la UI/SSE/JSON
// muestran la forma legible. La reparación se declara en la respuesta.
const MAP = [
  [/Â·/g, '·'], [/Â¡/g, '¡'], [/Â¿/g, '¿'], [/Â«/g, '«'], [/Â»/g, '»'],
  [/Ã¡/g, 'á'], [/Ã©/g, 'é'], [/Ã­/g, 'í'], [/Ã³/g, 'ó'], [/Ãº/g, 'ú'],
  [/ÃÁ/g, 'Á'], [/Ã‰/g, 'É'], [/Ã\x8d/g, 'Í'], [/Ã“/g, 'Ó'], [/Ãš/g, 'Ú'],
  [/Ã±/g, 'ñ'], [/Ã‘/g, 'Ñ'], [/Ã¼/g, 'ü'], [/Ãœ/g, 'Ü'],
  [/â€“/g, '–'], [/â€”/g, '—'], [/â€œ/g, '“'], [/â€\x9d/g, '”'], [/â€˜/g, '‘'], [/â€™/g, '’'],
  [/â€¦/g, '…'], [/â‚¬/g, '€'], [/ï¿½/g, ''],
];

export function cleanString(value) {
  if (typeof value !== 'string') return value;
  let out = value;
  for (const [re, to] of MAP) out = out.replace(re, to);
  return out;
}

export function cleanDeep(value) {
  if (typeof value === 'string') return cleanString(value);
  if (Array.isArray(value)) return value.map(cleanDeep);
  if (value && typeof value === 'object') {
    const out = {};
    for (const [k, v] of Object.entries(value)) out[k] = cleanDeep(v);
    return out;
  }
  return value;
}
