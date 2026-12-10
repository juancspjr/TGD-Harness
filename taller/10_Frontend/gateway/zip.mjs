// TGD · gateway/zip.mjs — ZIP nativo (deflate) sin dependencias npm.
// Escribe y lee paquetes pequeños/medianos para exportar la sesión.
import { deflateRawSync, inflateRawSync } from 'node:zlib';

const CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n += 1) {
    let c = n;
    for (let k = 0; k < 8; k += 1) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    t[n] = c >>> 0;
  }
  return t;
})();

export function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i += 1) c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

function dosTime(d = new Date()) {
  const time = ((d.getHours() & 0x1f) << 11) | ((d.getMinutes() & 0x3f) << 5) | (Math.floor(d.getSeconds() / 2) & 0x1f);
  const date = (((d.getFullYear() - 1980) & 0x7f) << 9) | (((d.getMonth() + 1) & 0x0f) << 5) | (d.getDate() & 0x1f);
  return { time, date };
}

function u16(n) { const b = Buffer.alloc(2); b.writeUInt16LE(n & 0xffff); return b; }
function u32(n) { const b = Buffer.alloc(4); b.writeUInt32LE(n >>> 0); return b; }

export function zipFiles(files, { date = new Date() } = {}) {
  const names = Object.keys(files).sort();
  const { time, date: dosDate } = dosTime(date);
  const locals = [];
  const centrals = [];
  let offset = 0;
  for (const name of names) {
    const raw = Buffer.isBuffer(files[name]) ? files[name] : Buffer.from(String(files[name]), 'utf8');
    const comp = deflateRawSync(raw, { level: 6 });
    const method = comp.length < raw.length ? 8 : 0;
    const body = method === 8 ? comp : raw;
    const nameBuf = Buffer.from(name, 'utf8');
    const crc = crc32(raw);
    const local = Buffer.concat([
      u32(0x04034b50), u16(20), u16(0x0800), u16(method), u16(time), u16(dosDate),
      u32(crc), u32(body.length), u32(raw.length), u16(nameBuf.length), u16(0), nameBuf, body,
    ]);
    locals.push(local);
    const central = Buffer.concat([
      u32(0x02014b50), u16(20), u16(20), u16(0x0800), u16(method), u16(time), u16(dosDate),
      u32(crc), u32(body.length), u32(raw.length), u16(nameBuf.length), u16(0), u16(0),
      u16(0), u16(0), u32(0), u32(offset), nameBuf,
    ]);
    centrals.push(central);
    offset += local.length;
  }
  const central = Buffer.concat(centrals);
  const end = Buffer.concat([
    u32(0x06054b50), u16(0), u16(0), u16(names.length), u16(names.length),
    u32(central.length), u32(offset), u16(0),
  ]);
  return Buffer.concat([...locals, central, end]);
}

export function unzipFiles(buf) {
  if (!Buffer.isBuffer(buf) || buf.length < 22) throw Object.assign(new Error('ZIP_INVALIDO'), { code: 'ZIP_INVALIDO' });
  let eocd = -1;
  for (let i = buf.length - 22; i >= Math.max(0, buf.length - 65557); i -= 1) {
    if (buf.readUInt32LE(i) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) throw Object.assign(new Error('ZIP_SIN_EOCD'), { code: 'ZIP_SIN_EOCD' });
  const count = buf.readUInt16LE(eocd + 10);
  const cdOffset = buf.readUInt32LE(eocd + 16);
  const out = {};
  let p = cdOffset;
  for (let i = 0; i < count; i += 1) {
    if (buf.readUInt32LE(p) !== 0x02014b50) throw Object.assign(new Error('ZIP_CENTRAL_INVALIDO'), { code: 'ZIP_CENTRAL_INVALIDO' });
    const method = buf.readUInt16LE(p + 10);
    const crc = buf.readUInt32LE(p + 16);
    const compSize = buf.readUInt32LE(p + 20);
    const rawSize = buf.readUInt32LE(p + 24);
    const nameLen = buf.readUInt16LE(p + 28);
    const extraLen = buf.readUInt16LE(p + 30);
    const commentLen = buf.readUInt16LE(p + 32);
    const localOffset = buf.readUInt32LE(p + 42);
    const name = buf.subarray(p + 46, p + 46 + nameLen).toString('utf8');
    if (buf.readUInt32LE(localOffset) !== 0x04034b50) throw Object.assign(new Error('ZIP_LOCAL_INVALIDO'), { code: 'ZIP_LOCAL_INVALIDO' });
    const lNameLen = buf.readUInt16LE(localOffset + 26);
    const lExtraLen = buf.readUInt16LE(localOffset + 28);
    const start = localOffset + 30 + lNameLen + lExtraLen;
    const body = buf.subarray(start, start + compSize);
    let raw;
    if (method === 0) raw = body;
    else if (method === 8) raw = inflateRawSync(body);
    else throw Object.assign(new Error(`ZIP_METODO_${method}`), { code: 'ZIP_METODO_NO_SOPORTADO' });
    if (raw.length !== rawSize || crc32(raw) !== crc) throw Object.assign(new Error(`ZIP_CRC_${name}`), { code: 'ZIP_CRC_INVALIDO' });
    out[name] = raw;
    p += 46 + nameLen + extraLen + commentLen;
  }
  return out;
}
