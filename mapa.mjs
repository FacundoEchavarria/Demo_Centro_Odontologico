// Dibuja mapa.svg con las calles reales alrededor del consultorio (datos de OpenStreetMap).
// Uso: node mapa.mjs. Hace falta solo si cambia "ubicacion" en datos.mjs.
import { writeFileSync } from 'node:fs';
import d from './datos.mjs';

const { lat, lon } = d.ubicacion;
const ANCHO = 1200;
const ALTO = 900;
const METROS = 1150; // ancho de la zona dibujada
const porMetro = ANCHO / METROS;
const mLat = 111320;
const mLon = mLat * Math.cos((lat * Math.PI) / 180);
const dLat = (METROS * 0.42) / mLat;
const dLon = (METROS * 0.55) / mLon;

const url = `https://api.openstreetmap.org/api/0.6/map.json?bbox=${lon - dLon},${lat - dLat},${lon + dLon},${lat + dLat}`;
const r = await fetch(url, { headers: { 'User-Agent': 'demo-map/1.0' } });
if (!r.ok) throw new Error(`OpenStreetMap respondió ${r.status}. Probá de nuevo en un rato.`);
const { elements } = await r.json();
const nodos = new Map(elements.filter((x) => x.type === 'node').map((n) => [n.id, n]));
const xy = (id) => {
  const n = nodos.get(id);
  return [Math.round(ANCHO / 2 + (n.lon - lon) * mLon * porMetro), Math.round(ALTO / 2 - (n.lat - lat) * mLat * porMetro)];
};
const trazo = (ids) => `M${ids.map((i) => xy(i).join(' ')).join('L')}`;
const vias = elements.filter((x) => x.type === 'way' && x.tags && x.nodes.every((n) => nodos.has(n)));
const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');

const verdes = vias.filter((w) => /park|garden|pitch/.test(w.tags.leisure ?? '') || w.tags.landuse === 'grass');
const grupos = { chica: [], media: [], grande: [] };
for (const w of vias) {
  const h = w.tags.highway;
  if (/^(primary|secondary)/.test(h)) grupos.grande.push(w);
  else if (/^(tertiary)/.test(h)) grupos.media.push(w);
  else if (/^(residential|living_street|unclassified)$/.test(h)) grupos.chica.push(w);
}

// Un nombre por calle, sobre su tramo recto más largo y sin pisar otros nombres ni el marcador.
const tramos = [];
for (const w of [...grupos.grande, ...grupos.media, ...grupos.chica]) {
  if (!w.tags.name) continue;
  for (let i = 0; i < w.nodes.length - 1; i++) {
    const [a, b] = [xy(w.nodes[0]), xy(w.nodes.at(-1))];
    const largo = Math.hypot(b[0] - a[0], b[1] - a[1]);
    tramos.push({ nombre: w.tags.name, grande: grupos.grande.includes(w), largo, x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, ang: (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI });
    break;
  }
}
const usados = new Set();
const puestos = [];
const nombres = [];
const poner = (nombre, x, y, a, grande) => {
  const ang = a > 90 ? a - 180 : a < -90 ? a + 180 : a;
  usados.add(nombre);
  puestos.push({ x, y, m: nombre.length * (grande ? 5.6 : 4.6) });
  nombres.push(`<text transform="translate(${Math.round(x)} ${Math.round(y)}) rotate(${ang.toFixed(1)})" dy=".34em"${grande ? ' class="g"' : ''}>${esc(nombre)}</text>`);
};

// Las avenidas llevan el nombre cerca del marcador, para que se lea también en el celular.
const puntos = grupos.grande.filter((w) => w.tags.name).flatMap((w) => w.nodes.slice(1).flatMap((id, i) => {
  const [a, b] = [xy(w.nodes[i]), xy(id)];
  const largo = Math.hypot(b[0] - a[0], b[1] - a[1]);
  return Array.from({ length: Math.ceil(largo / 10) }, (_, k) => {
    const t = (k * 10) / largo;
    const [x, y] = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    return { nombre: w.tags.name, x, y, ang: (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI, lejos: Math.abs(Math.hypot(x - ANCHO / 2, y - ALTO / 2) - 150) };
  });
}));
for (const p of puntos.sort((a, b) => a.lejos - b.lejos)) {
  const m = p.nombre.length * 5.6;
  if (usados.has(p.nombre) || p.y < m || p.y > ALTO - m || puestos.some((q) => Math.hypot(q.x - p.x, q.y - p.y) < q.m + m)) continue;
  poner(p.nombre, p.x, p.y, p.ang, true);
}
puestos.push({ x: ANCHO / 2, y: ALTO / 2 - 40, m: 60 });
for (const t of tramos.sort((a, b) => b.grande - a.grande || b.largo - a.largo)) {
  const m = t.nombre.length * 4.6;
  if (usados.has(t.nombre) || t.largo < m * 2.1) continue;
  if (t.x < m || t.x > ANCHO - m || t.y < 60 || t.y > ALTO - 60) continue;
  if (puestos.some((p) => Math.hypot(p.x - t.x, p.y - t.y) < p.m + m * 0.75)) continue;
  poner(t.nombre, t.x, t.y, t.ang, false);
}

writeFileSync(new URL('./mapa.svg', import.meta.url), `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${ANCHO} ${ALTO}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path class="v" d="${verdes.map((w) => `${trazo(w.nodes)}Z`).join('')}"/>${Object.entries(grupos).map(([k, ws]) => `<path class="${k}" d="${ws.map((w) => trazo(w.nodes)).join('')}"/>`).join('')}${nombres.join('')}</svg>`);
console.log(`Listo: mapa.svg (${vias.length} vías, ${nombres.length} nombres)`);
