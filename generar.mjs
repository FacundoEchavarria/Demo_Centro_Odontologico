// Arma index.html a partir de datos.mjs. Uso: node generar.mjs
import { writeFileSync } from 'node:fs';
import d from './datos.mjs';

if (d.whatsapp && !/^\d{10,15}$/.test(d.whatsapp)) throw new Error('El WhatsApp lleva solo números, con código de país.');

const e = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const nota = (t) => (d.esDemo ? `<p class="nota"><strong>Nota de la demo:</strong> ${e(t)}</p>` : '');
const marca = `${d.nombre} ${d.rubro}`;
const radio = (name, value, texto) => `<label class="opcion"><input type="radio" name="${name}" value="${e(value)}"><span>${e(texto)}</span></label>`;
const MUELA = 'M16 4C9 1 3 5 3 12c0 6 3 8 4 14 .7 4 1 8 3.400 8 2.600 0 2-9 5.600-9s3 9 5.600 9c2.400 0 2.700-4 3.400-8 1-6 4-8 4-14 0-7-6-11-13-8Z';
const icono = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -1 38 38"><rect x="-3" y="-1" width="38" height="38" fill="${d.colores.profundo}"/><path d="${MUELA}" fill="#fff" transform="translate(3.200 3.500) scale(.8)"/></svg>`;
const logo = `<svg viewBox="0 0 32 36" aria-hidden="true"><path d="${MUELA}"/></svg>`;

const html = `<!doctype html>
<html lang="es-AR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${e(marca)} | Consultorio en ${e(d.zona)}</title>
<meta name="description" content="Consultorio odontológico en ${e(d.zona)}. Contanos qué te pasa y pedí turno por WhatsApp.">
<meta property="og:title" content="${e(marca)}">
<meta property="og:description" content="Contanos qué te pasa y pedí turno por WhatsApp.">
<meta name="theme-color" content="${d.colores.profundo}">
${d.esDemo ? '<meta name="robots" content="noindex">' : ''}
<link rel="icon" href="data:image/svg+xml,${encodeURIComponent(icono)}">
<script>if(!matchMedia("(prefers-reduced-motion: reduce)").matches)document.documentElement.classList.add("anima")</script>
<link rel="stylesheet" href="estilos.css">
<style>:root{${Object.entries(d.colores).map(([k, v]) => `--${k}:${v}`).join(';')}}</style>
</head>
<body>
<a class="saltar" href="#pedido">Ir al pedido de turno</a>

<header class="cabecera" id="inicio">
  ${d.esDemo ? '<p class="aviso">Sitio de demostración. El consultorio, el equipo y los datos son ficticios.</p>' : ''}
  <a class="marca" href="#inicio">${logo}<span>${e(d.nombre)}</span> <small>${e(d.rubro)}</small></a>
  <nav aria-label="Principal">
    <a href="#tratamientos">Tratamientos</a>
    <a href="#equipo">Equipo</a>
    <a href="#coberturas">Obras sociales</a>
    <a href="#ubicacion">Cómo llegar</a>
  </nav>
  <a class="boton chico" href="#pedido">Pedir turno</a>
</header>

<main>
<section class="viaje" id="viaje">
  <div class="escena">
    <div class="luz" aria-hidden="true"></div>
    <div class="pieza">
      <canvas width="760" height="950" data-cuadros="cuadros/muela" data-total="90" role="img" aria-label="Muela en 3D que se abre y muestra el esmalte, la dentina y la pulpa"></canvas>
      ${d.capas.map((_, i) => `<i class="punto p${i + 1}" aria-hidden="true"></i>`).join('')}
    </div>
    <div class="paso inicio">
      <h1>${e(d.titulo)}</h1>
      <p>${e(d.bajada)}</p>
      <a class="boton" href="#pedido">Pedir turno</a>
    </div>
    ${d.capas.map((c, i) => `<div class="paso capa c${i + 1}"><h2>${e(c.nombre)}</h2><p>${e(c.texto)}</p></div>`).join('\n    ')}
    <div class="paso cierre"><p class="frase">${e(d.cierre)}</p><a class="boton" href="#pedido">Elegir motivo y horario</a></div>
  </div>
</section>

<form id="pedido" class="pedido" data-whatsapp="${e(d.whatsapp)}" novalidate>
  <div class="preguntas-turno">
    <h2>Pedí tu turno</h2>
    <fieldset data-paso="motivo">
      <legend>¿Qué te pasa?</legend>
      <div class="opciones">${d.motivos.map((m) => `<label class="opcion"><input type="radio" name="motivo" value="${e(m.mensaje)}" data-id="${m.id}"><span>${e(m.texto)}</span></label>`).join('')}</div>
      <p class="error" hidden>Elegí un motivo para que sepamos cuánto tiempo reservar.</p>
      <p class="urgencia" id="urgencia" role="status" hidden>Si tenés fiebre, la cara hinchada o te cuesta tragar o respirar, no esperes el turno: andá ya a una guardia.</p>
    </fieldset>
    <fieldset data-paso="cobertura">
      <legend>¿Cómo te atendés?</legend>
      <div class="opciones">${radio('cobertura', 'Particular', 'Particular')}${radio('cobertura', 'obra', 'Con obra social')}</div>
      <label class="campo" id="campo-obra" hidden><span class="oculto">Obra social o prepaga</span>
        <select name="obra"><option value="">¿Cuál tenés?</option>${d.obrasSociales.map((o) => `<option>${e(o)}</option>`).join('')}<option value="Otra">Otra</option></select>
      </label>
      <p class="error" hidden>Elegí cómo te atendés y cuál es tu cobertura.</p>
    </fieldset>
    <fieldset data-paso="horario">
      <legend>¿Cuándo te queda bien?</legend>
      <div class="opciones">${radio('horario', 'Lo antes posible', 'Lo antes posible')}${radio('horario', 'A la mañana', 'A la mañana')}${radio('horario', 'A la tarde', 'A la tarde')}</div>
      <p class="error" hidden>Elegí un horario.</p>
    </fieldset>
  </div>
  <div class="mensaje">
    <p class="mensaje-titulo">Así nos llega tu mensaje</p>
    <p class="globo" id="mensaje"></p>
    <button class="boton" type="submit">Enviar por WhatsApp</button>
    <p class="listo" id="listo" role="status"></p>
  </div>
</form>

<section id="tratamientos" class="tratamientos">
  <div class="macro"><img src="cuadros/macro.webp" width="1500" height="1200" loading="lazy" alt="Primer plano del esmalte de una muela en 3D"></div>
  <h2>Qué hacemos, dicho en fácil</h2>
  <dl>
    ${d.tratamientos.map(([t, x]) => `<div><dt>${e(t)}</dt><dd>${e(x)}</dd></div>`).join('\n    ')}
  </dl>
</section>

<section class="implante" id="implante">
  <div class="escena">
    <div class="pieza"><canvas width="760" height="950" data-cuadros="cuadros/implante" data-total="60" role="img" aria-label="Implante en 3D que se arma: tornillo, pilar y corona"></canvas></div>
    <div class="implante-texto">
      <h2>${e(d.implante.titulo)}</h2>
      <ul>${d.implante.partes.map(([t, x]) => `<li><h3>${e(t)}</h3><p>${e(x)}</p></li>`).join('')}</ul>
      <p class="aclara">${e(d.implante.nota)}</p>
    </div>
  </div>
</section>

<section class="visita">
  <h2>Tu primera visita</h2>
  <ol>
    ${d.primeraVisita.map(([t, x]) => `<li><h3>${e(t)}</h3><p>${e(x)}</p></li>`).join('\n    ')}
  </ol>
</section>

<section id="equipo" class="equipo">
  <h2>Quiénes te atienden</h2>
  <ul>
    ${d.equipo.map((p) => `<li><h3>${e(p.nombre)}</h3><p>${e(p.area)}</p></li>`).join('\n    ')}
  </ul>
  ${nota('acá van las fotos reales, con la matrícula de cada profesional y el enlace a las reseñas de Google.')}
</section>

<section id="coberturas" class="coberturas">
  <h2>Obras sociales y prepagas</h2>
  <ul>${d.obrasSociales.map((o) => `<li>${e(o)}</li>`).join('')}</ul>
  <p>Lista ${d.esDemo ? 'de ejemplo, ' : ''}actualizada en ${e(d.obrasActualizado)}. La cobertura depende de tu plan: te la confirmamos por WhatsApp antes de que vengas. También atendemos de forma particular.</p>
</section>

<section class="preguntas">
  <h2>Antes de venir</h2>
  <div>
    ${d.preguntas.map(([p, r]) => `<details><summary>${e(p)}<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 10h16"/><path class="palo" d="M10 2v16"/></svg></summary><p>${e(r)}</p></details>`).join('\n    ')}
  </div>
</section>

<section id="ubicacion" class="ubicacion">
  <h2>${e(d.calle)} ${e(d.numero)}<span>${e(d.zona)}</span></h2>
  <div>
    <dl>${d.horarios.map(([a, b]) => `<div><dt>${e(a)}</dt><dd>${e(b)}</dd></div>`).join('')}</dl>
    <a class="boton" href="${e(d.mapa)}" target="_blank" rel="noopener">Abrir en Google Maps</a>
  </div>
</section>
</main>

<footer class="pie"><p>${e(marca)}</p><p>${d.esDemo ? 'Sitio de demostración con datos ficticios.' : e(`${d.calle} ${d.numero}, ${d.zona}`)}</p></footer>
<div class="barra" id="barra"><a href="#pedido">Pedir turno</a><a href="#ubicacion">Cómo llegar</a></div>
<script src="pedido.js"></script>
<script src="escenas.js"></script>
</body>
</html>
`;

writeFileSync(new URL('./index.html', import.meta.url), html);
console.log('Listo: index.html');
