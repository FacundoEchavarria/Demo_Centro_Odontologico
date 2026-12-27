// Arma la carpeta "publico" con lo único que va a internet. Uso: node preparar.mjs
import { cp, mkdir, readdir, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

process.chdir(fileURLToPath(new URL('.', import.meta.url)));
await import('./generar.mjs');

const destino = 'publico';
const incluir = ['index.html', 'compartir.jpg', 'estilos.css', 'escenas.js', 'pedido.js', 'secciones.js', 'cuadros', 'fuentes', 'logos'];
await rm(destino, { recursive: true, force: true });
await mkdir(destino);
for (const ruta of incluir) await cp(ruta, `${destino}/${ruta}`, { recursive: true });

// Las imágenes conservan su nombre al cambiar: se guardan una hora y después se revisan.
await writeFile(`${destino}/_headers`, `/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()
/cuadros/*
  Cache-Control: public, max-age=3600, stale-while-revalidate=604800
/logos/*
  Cache-Control: public, max-age=3600, stale-while-revalidate=604800
/fuentes/*
  Cache-Control: public, max-age=31536000, immutable
`);

// Control: todo archivo nombrado en la página tiene que estar en la carpeta.
const textos = await Promise.all(['index.html', 'estilos.css'].map((f) => readFile(`${destino}/${f}`, 'utf8')));
const usados = new Set(textos.join('\n').match(/(?:cuadros|logos|fuentes)\/[\w/-]+\.\w+|(?<=src=")\w+\.js/g));
for (const f of usados) await stat(`${destino}/${f}`);

const archivos = (await readdir(destino, { recursive: true, withFileTypes: true })).filter((f) => f.isFile());
let peso = 0;
for (const f of archivos) peso += (await stat(`${f.parentPath}/${f.name}`)).size;
console.log(`Listo: ${archivos.length} archivos, ${(peso / 1e6).toFixed(1)} MB en ${destino}/`);
