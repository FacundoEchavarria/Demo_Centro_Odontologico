// Arma index.html a partir de datos.mjs. Uso: node generar.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import d from './datos.mjs';

if (d.whatsapp && !/^\d{10,15}$/.test(d.whatsapp)) throw new Error('El WhatsApp lleva solo números, con código de país.');

const e = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const nota = (t) => (d.esDemo ? `<p class="nota"><strong>Nota de la demo:</strong> ${e(t)}</p>` : '');
const marca = `${d.nombre} ${d.rubro}`;
const radio = (name, value, texto) => `<label class="opcion"><input type="radio" name="${name}" value="${e(value)}"><span>${e(texto)}</span></label>`;
const MUELA = 'M16 4C9 1 3 5 3 12c0 6 3 8 4 14 .7 4 1 8 3.400 8 2.600 0 2-9 5.600-9s3 9 5.600 9c2.400 0 2.700-4 3.400-8 1-6 4-8 4-14 0-7-6-11-13-8Z';
const icono = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -1 38 38"><rect x="-3" y="-1" width="38" height="38" fill="${d.colores.profundo}"/><path d="${MUELA}" fill="#fff" transform="translate(3.200 3.500) scale(.8)"/></svg>`;
const logo = `<svg viewBox="0 0 32 36" aria-hidden="true"><path d="${MUELA}"/></svg>`;

const whatsapp = `<svg class="wa" viewBox="0 0 24 24" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>`;
const flecha = '<svg class="flecha" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10h13M11 5l5 5-5 5"/></svg>';
const mapa = readFileSync(new URL('./mapa.svg', import.meta.url), 'utf8');
const objeto = (n, w = 1000, h = 1000) => `<img src="cuadros/objetos/${n}.webp" width="${w}" height="${h}" loading="lazy" alt="">`;
const medidas = (n) => (/conducto|implante/.test(n) ? [760, 950] : []);
// Texto enorme que entra letra por letra. Los lectores de pantalla leen la palabra entera.
const gigante = (etiqueta, clase, texto, leido = texto) => `<${etiqueta} class="gigante ${clase}"><span class="oculto">${e(leido)}</span>${[...texto].map((l, i) => `<span class="letra" aria-hidden="true" style="--i:${i}">${e(l)}</span>`).join('')}</${etiqueta}>`;
// Lugares donde el scroll del celular frena, uno por etapa (de 0 a 1 dentro de la sección).
const frenos = (ps) => ps.map((p) => `<span class="freno" style="--en:${p}" aria-hidden="true"></span>`).join('');
const SECCIONES = { coberturas: 'Obras sociales', tratamientos: 'Tratamientos', visita: 'Primera visita', equipo: 'Equipo', ubicacion: 'Cómo llegar' };
const enlaces = (ids) => ids.map((id) => `<a href="#${id}">${SECCIONES[id]}</a>`).join('');
const dudas = `https://wa.me/${d.whatsapp}?text=${encodeURIComponent('Hola, tengo una consulta.')}`;

const html = `<!doctype html>
<html lang="es-AR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${e(marca)} | Consultorio en ${e(d.zona)}</title>
<meta name="description" content="Consultorio odontológico en ${e(d.zona)}. Contanos qué te pasa y pedí turno por WhatsApp.">
<meta property="og:title" content="${e(marca)}">
<meta property="og:description" content="Contanos qué te pasa y pedí turno por WhatsApp.">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_AR">
<meta property="og:url" content="${d.sitio}/">
<meta property="og:image" content="${d.sitio}/compartir.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${e(marca)}: una muela en 3D sobre fondo azul verdoso">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="${d.colores.profundo}">
${d.esDemo ? '<meta name="robots" content="noindex">' : ''}
<link rel="icon" href="data:image/svg+xml,${encodeURIComponent(icono)}">
<script>
// Con movimiento reducido o poca altura (celular acostado, zoom) la página va sin escenas fijas.
(() => {
  const menos = matchMedia('(prefers-reduced-motion: reduce)');
  const tactil = matchMedia('(pointer: coarse)');
  let ancho;
  const medir = () => {
    // En el celular la barra del navegador cambia el alto al bajar: ahí solo cuenta girar la pantalla.
    if (innerWidth === ancho && tactil.matches) return;
    ancho = innerWidth;
    document.documentElement.classList.toggle('anima', !menos.matches && innerHeight >= 544);
  };
  medir();
  addEventListener('resize', medir);
})();
</script>
<link rel="stylesheet" href="estilos.css">
<style>:root{${Object.entries(d.colores).map(([k, v]) => `--${k}:${v}`).join(';')}}</style>
</head>
<body>
<a class="saltar" href="#pedido">Ir al pedido de turno</a>

<header class="cabecera" id="inicio">
  ${d.esDemo ? '<p class="aviso">Sitio de demostración. El consultorio, el equipo y los datos son ficticios.</p>' : ''}
  <a class="marca" href="#inicio">${logo}<span>${e(d.nombre)}</span> <small>${e(d.rubro)}</small></a>
  <nav aria-label="Principal">
    ${enlaces(['coberturas', 'tratamientos', 'equipo', 'ubicacion'])}
  </nav>
  <a class="boton chico" href="#pedido">Pedir turno</a>
  <button class="abre-menu" type="button" popovertarget="menu">Menú</button>
</header>

<main>
<section class="viaje" id="viaje">
  ${frenos([0, 0.25, 0.48, 0.71, 0.95])}
  <div class="escena">
    <div class="luz" aria-hidden="true"></div>
    ${gigante('h1', 'inicio', d.nombre, marca)}
    <div class="pieza">
      <canvas width="760" height="950" data-cuadros="cuadros/muela" data-total="179" role="img" aria-label="Muela en 3D que se abre y muestra el esmalte, la dentina y la pulpa"></canvas>
      ${d.capas.map((_, i) => `<i class="punto p${i + 1}" aria-hidden="true"></i>`).join('')}
    </div>
    <div class="paso inicio">
      <p class="frase">${e(d.titulo)}</p>
      <p>${e(d.bajada)}</p>
      <a class="boton" href="#pedido">Pedir turno</a>
    </div>
    ${d.capas.map((c, i) => `${gigante('h2', `c${i + 1}`, c.nombre)}
    <div class="paso capa c${i + 1}"><p>${e(c.texto)}</p><dl><div><dt>Qué sentís</dt><dd>${e(c.senti)}</dd></div><div><dt>Qué hacemos</dt><dd>${e(c.hacemos)}</dd></div></dl></div>`).join('\n    ')}
    <div class="paso cierre"><p class="frase">${e(d.cierre)}</p><a class="boton" href="#pedido">Elegir motivo y horario</a></div>
    <ol class="indice" aria-hidden="true">${d.capas.map((c) => `<li>${e(c.nombre)}</li>`).join('')}</ol>
  </div>
</section>

<form id="pedido" class="pedido" data-whatsapp="${e(d.whatsapp)}" novalidate>
  <div class="pedido-titulo">
    <h2>Pedí tu turno por ${whatsapp}<span>WhatsApp</span></h2>
    <p>Elegí tres cosas y te armamos el mensaje. Vos solo lo enviás.</p>
  </div>
  <ol class="avance-pedido" aria-label="Pasos del pedido">${[['motivo', 'Motivo'], ['cobertura', 'Cobertura'], ['horario', 'Horario']].map(([id, t]) => `<li><button type="button" data-ir="${id}">${t}</button></li>`).join('')}</ol>
  <div class="preguntas-turno">
    <fieldset class="motivos" data-paso="motivo" role="radiogroup" aria-required="true" aria-describedby="error-motivo">
      <legend>¿Qué te pasa?</legend>
      <p class="error" id="error-motivo" hidden>Elegí un motivo para que sepamos cuánto tiempo reservar.</p>
      <div class="opciones">${d.motivos.map((m) => `<label class="opcion"><input type="radio" name="motivo" value="${e(m.mensaje)}" data-id="${m.id}"><span><b>${e(m.texto)}</b><small><i>${e(m.detalle)}</i></small>${objeto(m.imagen, ...medidas(m.imagen))}</span></label>`).join('')}</div>
      <p class="urgencia" id="urgencia" role="status" hidden>Si tenés fiebre, la cara hinchada o te cuesta tragar o respirar, no esperes el turno: andá ya a una guardia.</p>
    </fieldset>
    <fieldset data-paso="cobertura" role="radiogroup" aria-required="true" aria-describedby="error-cobertura">
      <legend>¿Cómo te atendés?</legend>
      <p class="error" id="error-cobertura" hidden>Elegí cómo te atendés.</p>
      <div class="opciones segmento">${radio('cobertura', 'Particular', 'Particular')}${radio('cobertura', 'obra', 'Con obra social')}</div>
    </fieldset>
    <fieldset data-paso="horario" role="radiogroup" aria-required="true" aria-describedby="error-horario">
      <legend>¿Cuándo te queda bien?</legend>
      <p class="error" id="error-horario" hidden>Elegí un horario.</p>
      <div class="opciones segmento">${radio('horario', 'Lo antes posible', 'Lo antes posible')}${radio('horario', 'A la mañana', 'A la mañana')}${radio('horario', 'A la tarde', 'A la tarde')}</div>
    </fieldset>
    <fieldset class="obras" id="campo-obra" hidden role="radiogroup" aria-required="true" aria-describedby="error-obra">
      <legend>¿Cuál tenés?</legend>
      <p class="error" id="error-obra" hidden>Elegí tu obra social o prepaga.</p>
      <div class="opciones">${d.obrasSociales.map((o) => `<label class="opcion"><input type="radio" name="obra" value="${e(o.nombre)}"><span><img src="logos/${o.logo}" alt="${o.conNombre ? '' : e(o.nombre)}">${o.conNombre ? `<b>${e(o.nombre)}</b>` : ''}</span></label>`).join('')}<label class="opcion"><input type="radio" name="obra" value="Otra"><span><b>Otra</b></span></label></div>
    </fieldset>
  </div>
  <button class="boton oscuro siguiente" type="button" hidden>Siguiente</button>
  <div class="chat" tabindex="-1">
    <div class="chat-cabeza">${logo}<p>${e(marca)}<small>Chat de WhatsApp</small></p>${whatsapp}</div>
    <div class="chat-cuerpo">
      <p class="chat-nota">Así nos llega tu mensaje</p>
      <p class="globo" id="mensaje"></p>
    </div>
    <div class="chat-pie">
      <button class="boton verde" type="submit">${whatsapp}Enviar por WhatsApp</button>
      <p class="listo" id="listo" role="status">Se abre WhatsApp con el mensaje ya escrito.</p>
    </div>
  </div>
</form>

<section id="coberturas" class="coberturas">
  <div>
    <h2>Obras sociales y prepagas</h2>
    <p>Tocá la tuya y la sumamos a tu pedido de turno.</p>
    <p class="fecha">Lista ${d.esDemo ? 'de ejemplo, ' : ''}actualizada en ${e(d.obrasActualizado)}. La cobertura depende de tu plan: te la confirmamos antes de que vengas. También atendemos de forma particular.</p>
  </div>
  <ul>${d.obrasSociales.map((o) => `<li><a href="#pedido" data-obra="${e(o.nombre)}"${o.conNombre ? ' class="con-nombre"' : ''}><img src="logos/${o.logo}" alt="${o.conNombre ? '' : e(o.nombre)}" loading="lazy">${o.conNombre ? `<span>${e(o.nombre)}</span>` : ''}</a></li>`).join('')}</ul>
</section>

<div class="franja"><div class="macro"><img src="cuadros/macro.webp" width="1500" height="1200" loading="lazy" alt="Primer plano del esmalte de una muela en 3D"></div></div>

<section id="tratamientos" class="tratamientos">
  <div class="carrusel">
    <div class="escenario">
      <h2>Qué hacemos, dicho en fácil</h2>
      <ul class="paneles">
        ${d.tratamientos.map((t, i) => `<li class="panel c-${t.imagen}${i ? '' : ' activo'}">${objeto(t.imagen, ...medidas(t.imagen))}<button class="lomo" type="button" aria-expanded="${!i}">${e(t.nombre)}</button><div class="detalle"><h3>${e(t.nombre)}</h3><p>${e(t.texto)}</p><a class="ir" href="#pedido" data-motivo="${t.motivo}">Pedir turno ${flecha}</a></div></li>`).join('\n        ')}
      </ul>
    </div>
  </div>
</section>

<section class="implante" id="implante">
  ${frenos([0.16, 0.5, 0.84])}
  <div class="escena">
    <div class="pieza"><canvas width="760" height="950" data-cuadros="cuadros/implante" data-total="119" role="img" aria-label="Implante en 3D que se arma: tornillo, pilar y corona"></canvas></div>
    <div class="implante-texto">
      <h2>${e(d.implante.titulo)}</h2>
      <ul>${d.implante.partes.map(([t, x]) => `<li><h3>${e(t)}</h3><p>${e(x)}</p></li>`).join('')}</ul>
      <p class="aclara">${e(d.implante.nota)}</p>
    </div>
  </div>
</section>

<section class="visita" id="visita">
  ${frenos([0.08, 0.4, 0.74])}
  <div class="fijo">
  <h2>Tu primera visita</h2>
  <ol>
    ${d.primeraVisita.map((v) => `<li>${objeto(v.imagen)}<i aria-hidden="true"></i><div><h3>${e(v.nombre)}</h3><p>${e(v.texto)}</p></div></li>`).join('\n    ')}
  </ol>
  </div>
</section>

<section id="equipo" class="equipo">
  <h2>Quiénes te atienden</h2>
  <ul>
    ${d.equipo.map((p) => `<li><div class="retrato">${objeto(p.imagen)}</div><div class="ficha"><h3>${e(p.nombre)}</h3><p class="area">${e(p.area)}</p><p>${e(p.texto)}</p></div></li>`).join('\n    ')}
  </ul>
  ${nota('en lugar de los dibujos van las fotos reales, con la matrícula de cada profesional.')}
</section>

<section class="preguntas">
  <div class="preguntas-titulo">
    <h2>Antes de venir</h2>
    <p>¿Te quedó otra duda? Escribinos y te respondemos.</p>
    <a class="boton verde" href="${e(dudas)}" target="_blank" rel="noopener">${whatsapp}Hacer una consulta</a>
  </div>
  <div>
    ${d.preguntas.map(([p, r]) => `<details><summary>${e(p)}<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 10h16"/><path class="palo" d="M10 2v16"/></svg></summary><p>${e(r)}</p></details>`).join('\n    ')}
  </div>
</section>

<section id="ubicacion" class="ubicacion">
  <div class="mapa">
    ${mapa}
    <a class="pin" href="${e(d.mapa)}" target="_blank" rel="noopener" aria-label="Ver ${e(`${d.calle} ${d.numero}`)} en Google Maps">${logo}</a>
    <a class="creditos" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a>
  </div>
  <div class="lugar">
    <h2>${e(d.calle)} ${e(d.numero)}<span>${e(d.zona)}</span></h2>
    <dl>${d.horarios.map((h) => `<div><dt>${e(h.dias)}</dt>${h.turnos.map((t) => `<dd>${e(t)}</dd>`).join('')}</div>`).join('')}</dl>
    <a class="boton" href="${e(d.mapa)}" target="_blank" rel="noopener">Abrir en Google Maps</a>
    ${d.esDemo ? '<p class="nota">La avenida es real. La altura es de ejemplo.</p>' : ''}
  </div>
</section>
</main>

<footer class="pie">
  <div class="pie-datos">
    <p class="pie-frase">¿Te guardamos un lugar?</p>
    <a class="boton oscuro" href="#pedido">Pedir turno</a>
    <nav aria-label="Secciones">${enlaces(['coberturas', 'tratamientos', 'visita', 'equipo'])}</nav>
    <address>${e(d.calle)} ${e(d.numero)}<br>${e(d.zona)}<br><a href="${e(dudas)}" target="_blank" rel="noopener">Escribinos por WhatsApp</a></address>
  </div>
  <p class="pie-nombre" aria-hidden="true">${[...d.nombre].map((l) => `<span>${e(l)}</span>`).join('')}</p>
  <p class="pie-legal">${e(marca)}${d.esDemo ? '. Sitio de demostración con datos ficticios.' : ''}</p>
</footer>
<div class="barra" id="barra"><a href="#pedido">Pedir turno</a><button type="button" popovertarget="menu">Menú</button></div>
<nav class="menu" id="menu" popover aria-label="Menú">
  ${enlaces(Object.keys(SECCIONES))}
  <button type="button" popovertarget="menu" popovertargetaction="hide">Cerrar</button>
</nav>
<script src="pedido.js"></script>
<script src="escenas.js"></script>
<script src="secciones.js"></script>
</body>
</html>
`;

writeFileSync(new URL('./index.html', import.meta.url), html);
console.log('Listo: index.html');
