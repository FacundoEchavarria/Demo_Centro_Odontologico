// Las piezas 3D son secuencias de imágenes: el scroll elige qué cuadro se ve.
(() => {
  const raiz = document.documentElement;
  const mueve = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Sin escenas fijas, cada pieza muestra un solo cuadro.
  const quieta = () => !raiz.classList.contains('anima');
  const tactil = matchMedia('(pointer: coarse)').matches;
  const angosta = matchMedia('(max-width: 800px), (max-aspect-ratio: 1/1)');
  const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  // Curva que pasa por los puntos sin cambios bruscos de velocidad y sin volver atrás.
  const curva = (xs, ys) => {
    const s = xs.slice(1).map((x, i) => (ys[i + 1] - ys[i]) / (x - xs[i]));
    const m = xs.map((_, i) => {
      if (!i || i === s.length) return s[Math.min(i, s.length - 1)];
      return s[i - 1] * s[i] > 0 ? (2 * s[i - 1] * s[i]) / (s[i - 1] + s[i]) : 0;
    });
    return (x) => {
      if (x <= xs[0]) return ys[0];
      if (x >= xs.at(-1)) return ys.at(-1);
      const i = xs.findIndex((v) => x < v) - 1;
      const h = xs[i + 1] - xs[i];
      const t = (x - xs[i]) / h;
      return ys[i] + h * (m[i] * t + (3 * s[i] - 2 * m[i] - m[i + 1]) * t * t + (m[i] + m[i + 1] - 2 * s[i]) * t ** 3);
    };
  };
  const RITMO_MUELA = curva([0, 0.15, 0.37, 0.4, 0.57, 0.63, 0.82, 0.92, 1], [0, 0.28, 0.38, 0.4, 0.46, 0.62, 0.71, 0.97, 1]);
  const RITMO_IMPLANTE = curva([0, 0.2, 0.46, 0.56, 0.82, 1], [0, 0.1, 0.5, 0.5, 1, 1]);

  // La posición puede caer entre dos cuadros: se mezclan los vecinos y el movimiento no va a saltos.
  function pieza(seccion, reposo) {
    const canvas = seccion.querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const { cuadros } = canvas.dataset;
    const total = Number(canvas.dataset.total);
    const FIJOS = 4; // uno de cada cuatro queda siempre listo, como respaldo
    const VENTANA = 18; // y todos los que rodean al actual
    const archivos = [];
    const listos = new Map();
    const preparando = new Set();
    let cerca = true;
    let pedido = quieta() ? reposo : 0;
    let dibujado = '';

    // Tamaño justo para la pantalla: menos memoria y dibujo más liviano.
    const alto = Math.round(Math.min(950, Math.max(500, canvas.offsetHeight * Math.min(devicePixelRatio, 2))));
    canvas.height = alto;
    canvas.width = Math.round(alto * 0.8);
    const medida = { resizeWidth: canvas.width, resizeHeight: canvas.height, resizeQuality: 'high' };

    const bajar = (i) => (archivos[i] ??= (async () => {
      // Subir el número de versión si se vuelven a hacer los cuadros, para no mezclarlos con los guardados.
      const url = `${cuadros}/${String(i).padStart(3, '0')}.webp?v=2`;
      if (location.protocol !== 'file:') {
        const r = await fetch(url);
        if (!r.ok) throw new Error(url);
        return r.blob();
      }
      const img = new Image();
      img.src = url;
      await img.decode();
      return img;
    })().catch(() => { delete archivos[i]; }));

    const hace = (i) => i === reposo || (cerca && (i % FIJOS === 0 || i === total - 1 || Math.abs(i - pedido) <= VENTANA));
    async function preparar(i) {
      if (listos.has(i) || preparando.has(i)) return;
      preparando.add(i);
      const origen = await bajar(i);
      if (origen && hace(i)) {
        const lista = await createImageBitmap(origen, medida).catch(() => null);
        if (lista && hace(i)) {
          listos.set(i, lista);
          pintar();
        } else lista?.close();
      }
      preparando.delete(i);
    }

    let centro = -99;
    function acomodar() {
      if (quieta() || !cerca || Math.abs(pedido - centro) < 3) return;
      centro = pedido;
      for (const [i, img] of listos) if (!hace(i)) { img.close(); listos.delete(i); }
      const n = Math.round(pedido);
      for (let d = 0; d <= VENTANA; d++) {
        for (const i of [n + d, n - d]) if (i >= 0 && i < total && archivos[i]) preparar(i);
      }
    }

    function pintar() {
      let antes = Math.floor(pedido);
      let despues = Math.ceil(pedido);
      while (antes >= 0 && !listos.has(antes)) antes--;
      while (despues < total && !listos.has(despues)) despues++;
      if (antes < 0) antes = despues;
      if (despues >= total) despues = antes;
      if (!listos.has(antes)) return;
      let mezcla = despues > antes ? (pedido - antes) / (despues - antes) : 0;
      if (despues - antes > FIJOS) mezcla = Math.round(mezcla);
      const clave = `${antes} ${despues} ${mezcla.toFixed(2)}`;
      if (clave === dibujado) return;
      dibujado = clave;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.globalCompositeOperation = 'lighter';
      for (const [i, cuanto] of [[antes, 1 - mezcla], [despues, mezcla]]) {
        if (cuanto < 0.005) continue;
        ctx.globalAlpha = cuanto;
        ctx.drawImage(listos.get(i), 0, 0);
      }
    }

    function dibujar(n) {
      pedido = n;
      pintar();
      acomodar();
    }

    async function cargarTodo() {
      await preparar(quieta() ? reposo : 0);
      seccion.classList.add('lista');
      if (quieta()) return;
      for (const paso of [16, 4, 1]) {
        const tanda = [];
        for (let i = 0; i < total; i += paso) tanda.push(hace(i) ? preparar(i) : bajar(i));
        await Promise.all(tanda);
      }
      centro = -99;
      acomodar();
    }

    // Lejos de la pantalla se libera la memoria; al volver se prepara de nuevo.
    function acercar(si) {
      if (si === cerca) return;
      cerca = si;
      if (si) return cargarTodo();
      for (const [i, img] of listos) if (i !== reposo) { img.close(); listos.delete(i); }
    }
    return { dibujar, cargarTodo, acercar, reposar: () => dibujar(reposo), total };
  }

  const viaje = document.getElementById('viaje');
  const implante = document.getElementById('implante');
  const muela = pieza(viaje, 0);
  const tornillo = pieza(implante, 118);
  muela.cargarTodo();
  new IntersectionObserver((es, ob) => {
    if (es.some((x) => x.isIntersecting)) { ob.disconnect(); tornillo.cargarTodo(); }
  }, { rootMargin: '200% 0px' }).observe(implante);
  if (!mueve) return;
  for (const [seccion, p] of [[viaje, muela], [implante, tornillo]]) {
    new IntersectionObserver((es) => {
      if (seccion.classList.contains('lista')) p.acercar(es.at(-1).isIntersecting);
    }, { rootMargin: '200% 0px' }).observe(seccion);
  }

  const de = (c) => [...viaje.querySelectorAll(c)];
  // Cada capa ocupa su tramo del recorrido, sin huecos entre una y otra.
  const pasos = [
    [de('.inicio'), -1, 0.1],
    [de('.c1, .p1'), 0.13, 0.37],
    [de('.c2, .p2'), 0.38, 0.58],
    [de('.c3, .p3'), 0.59, 0.82],
    [de('.cierre'), 0.86, 2],
  ];
  const indice = viaje.querySelector('.indice');
  const partes = [...implante.querySelectorAll('li')];
  // Cada palabra por separado, para encenderlas con el scroll cuando el implante ya está armado.
  const bloques = [...partes, implante.querySelector('.aclara')].map((b) => {
    const p = b.querySelector('p') ?? b;
    const palabras = p.textContent.split(' ').map((t) => Object.assign(document.createElement('span'), { className: 'palabra', textContent: t }));
    p.replaceChildren(...palabras.flatMap((s, i) => (i ? [' ', s] : [s])));
    return palabras;
  });
  // En pantallas angostas las etapas parecen botones, y lo son: tocar una lleva hasta ella.
  partes.forEach((li, i) => li.addEventListener('click', () => {
    if (quieta() || !angosta.matches) return;
    const recorrido = implante.offsetHeight - implante.querySelector('.escena').offsetHeight;
    scrollTo({ top: implante.getBoundingClientRect().top + scrollY + recorrido * [0.16, 0.5, 0.84][i] });
  }));
  const macro = document.querySelector('.macro');

  // Se mide contra la escena y no contra la ventana, que cambia de alto con la barra del navegador.
  const avance = (el) => lim(-el.getBoundingClientRect().top / (el.offsetHeight - el.querySelector('.escena').offsetHeight));
  const seVe = (el) => {
    const r = el.getBoundingClientRect();
    return r.bottom > 0 && r.top < innerHeight;
  };
  // Dos suavizados encadenados: el movimiento arranca y frena de a poco, sin tirones.
  // En el celular tiene además un tope de velocidad: un envión no se saltea etapas.
  const seguidor = (inicio) => {
    let medio = inicio;
    let p = inicio;
    return (meta, k, tope, visible) => {
      medio += lim((meta - medio) * k, -tope, tope);
      p += (medio - p) * k;
      if (!visible || (Math.abs(meta - p) < 0.0002 && Math.abs(meta - medio) < 0.0002)) medio = p = meta;
      return p;
    };
  };
  let pv = avance(viaje);
  let pi = avance(implante);
  const seguirViaje = seguidor(pv);
  const seguirImplante = seguidor(pi);
  const luz = viaje.querySelector('.luz');
  let activo = false;
  let antes = 0;

  function cuadro(ahora) {
    if (quieta()) {
      muela.reposar();
      tornillo.reposar();
      luz.style.removeProperty('--pulpa-luz');
      activo = false;
      return;
    }
    // Suavizado por tiempo: tarda lo mismo en pantallas rápidas y lentas.
    const dt = Math.min(ahora - antes, 100);
    const k = 1 - Math.exp(-dt / 70);
    const tope = tactil ? dt * 0.0006 : 1;
    antes = ahora;
    const mv = avance(viaje);
    const mi = avance(implante);
    const conViaje = seVe(viaje);
    const conImplante = seVe(implante);
    const alMacro = macro.getBoundingClientRect().top;
    const alImplante = implante.getBoundingClientRect().top;
    pv = seguirViaje(mv, k, tope, conViaje);
    pi = seguirImplante(mi, k, tope, conImplante);

    if (conViaje) moverViaje();
    if (conImplante) (angosta.matches ? armarPorEtapas : armarImplante)();
    macro.style.setProperty('--ver', lim((innerHeight * 0.95 - alMacro) / (innerHeight * 0.8)));
    if (!tactil) implante.style.setProperty('--ver', lim((innerHeight - alImplante) / (innerHeight * 0.85)));

    if (pv !== mv || pi !== mi) requestAnimationFrame(cuadro);
    else activo = false;
  }

  function moverViaje() {
    muela.dibujar(RITMO_MUELA(pv) * (muela.total - 1));
    for (const [els, a, b] of pasos) for (const el of els) el.classList.toggle('activo', pv >= a && pv <= b);
    indice.classList.toggle('activo', pv > 0.11 && pv < 0.85);
    [...indice.children].forEach((li, i) => {
      const [, a, b] = pasos[i + 1];
      li.style.setProperty('--p', lim((pv - a) / (b - a)));
      li.classList.toggle('activo', pv >= a && pv <= b);
    });
    luz.style.setProperty('--pulpa-luz', lim((pv - 0.55) / 0.08) - lim((pv - 0.82) / 0.05));
  }

  // Pantallas angostas: las tres etapas siempre a la vista, y se abre la que se está armando.
  function armarPorEtapas() {
    tornillo.dibujar(RITMO_IMPLANTE(pi) * (tornillo.total - 1));
    implante.classList.remove('resalta', 'completo');
    partes.forEach((li, i) => {
      li.classList.add('activo');
      li.classList.toggle('actual', i === Math.min(2, Math.floor(pi * 3)));
      li.style.setProperty('--p', lim(pi * 3 - i));
    });
  }

  function armarImplante() {
    tornillo.dibujar(lim(pi / 0.5) * (tornillo.total - 1));
    partes.forEach((li, i) => li.classList.toggle('activo', pi >= [0, 0.17, 0.34][i]));
    const q = lim((pi - 0.54) / 0.4) * bloques.length;
    const foco = Math.min(partes.length - 1, Math.floor(q));
    const fin = q > partes.length;
    implante.classList.toggle('resalta', q > 0);
    implante.classList.toggle('completo', fin);
    implante.dataset.foco = q > 0 && !fin ? foco : '';
    partes.forEach((li, i) => li.classList.toggle('foco', q > 0 && i === foco));
    bloques.forEach((ps, i) => ps.forEach((s, n) => s.classList.toggle('on', (q - i) * 1.25 > (n + 0.5) / ps.length)));
  }
  const mover = () => { if (!activo) { activo = true; antes = performance.now(); requestAnimationFrame(cuadro); } };
  addEventListener('scroll', mover, { passive: true });
  // Al girar la pantalla puede cambiar de versión y faltar cuadros.
  let antesQuieta = quieta();
  addEventListener('resize', () => {
    if (quieta() !== antesQuieta) {
      antesQuieta = quieta();
      muela.cargarTodo();
      if (implante.classList.contains('lista')) tornillo.cargarTodo();
    }
    mover();
  });
  // Estado inicial de las dos piezas, aunque todavía no se vean.
  if (!quieta()) { moverViaje(); (angosta.matches ? armarPorEtapas : armarImplante)(); }
  mover();
})();
