// Las piezas 3D son secuencias de imágenes: el scroll elige qué cuadro se ve.
(() => {
  const raiz = document.documentElement;
  const mueve = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Sin escenas fijas, cada pieza muestra un solo cuadro.
  const quieta = () => !raiz.classList.contains('anima');
  const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const interpolar = (x, xs, ys) => {
    const i = Math.max(1, xs.findIndex((v) => x <= v));
    if (x >= xs.at(-1)) return ys.at(-1);
    return ys[i - 1] + ((ys[i] - ys[i - 1]) * (x - xs[i - 1])) / (xs[i] - xs[i - 1]);
  };

  function pieza(seccion, reposo) {
    const canvas = seccion.querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const { cuadros, total } = canvas.dataset;
    const imgs = [];
    let pedido = quieta() ? reposo : 0;
    let dibujado = -1;

    const cargar = (i) => new Promise((ok) => {
      if (imgs[i]) return ok();
      const img = new Image();
      img.onload = () => { imgs[i] = img; dibujar(pedido); ok(); };
      img.onerror = ok;
      img.src = `${cuadros}/${String(i).padStart(3, '0')}.webp`;
    });

    // Usa el cuadro cargado más cercano mientras llega el resto.
    function dibujar(n) {
      pedido = n;
      for (let d = 0; d < total; d++) {
        const k = imgs[n - d] ? n - d : imgs[n + d] ? n + d : -1;
        if (k < 0) continue;
        if (k !== dibujado) {
          ctx.clearRect(0, 0, canvas.width, canvas.height);
          ctx.drawImage(imgs[k], 0, 0, canvas.width, canvas.height);
          dibujado = k;
        }
        return;
      }
    }

    async function cargarTodo() {
      await cargar(quieta() ? reposo : 0);
      seccion.classList.add('lista');
      if (quieta()) return;
      for (const paso of [12, 4, 1]) {
        const tanda = [];
        for (let i = 0; i < total; i += paso) tanda.push(cargar(i));
        await Promise.all(tanda);
      }
    }
    return { dibujar, cargarTodo, reposar: () => dibujar(reposo), total: Number(total) };
  }

  const viaje = document.getElementById('viaje');
  const implante = document.getElementById('implante');
  const muela = pieza(viaje, 0);
  const tornillo = pieza(implante, 59);
  muela.cargarTodo();
  new IntersectionObserver((es, ob) => {
    if (es.some((x) => x.isIntersecting)) { ob.disconnect(); tornillo.cargarTodo(); }
  }, { rootMargin: '200% 0px' }).observe(implante);
  if (!mueve) return;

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
  const macro = document.querySelector('.macro');

  const avance = (el) => {
    const r = el.getBoundingClientRect();
    return lim(-r.top / (r.height - innerHeight));
  };
  let pv = avance(viaje);
  let pi = avance(implante);
  let activo = false;
  let antes = 0;

  function cuadro(ahora) {
    if (quieta()) {
      muela.reposar();
      tornillo.reposar();
      viaje.style.removeProperty('--pulpa-luz');
      activo = false;
      return;
    }
    // Suavizado por tiempo: tarda lo mismo en pantallas rápidas y lentas.
    const k = 1 - Math.exp(-Math.min(ahora - antes, 100) / 90);
    antes = ahora;
    const mv = avance(viaje);
    const mi = avance(implante);
    pv += (mv - pv) * k;
    pi += (mi - pi) * k;
    if (Math.abs(mv - pv) < 0.0004) pv = mv;
    if (Math.abs(mi - pi) < 0.0004) pi = mi;

    const u = interpolar(pv, [0, 0.15, 0.37, 0.4, 0.57, 0.63, 0.82, 0.92, 1], [0, 0.28, 0.38, 0.4, 0.46, 0.62, 0.71, 0.97, 1]);
    muela.dibujar(Math.round(u * (muela.total - 1)));
    for (const [els, a, b] of pasos) for (const el of els) el.classList.toggle('activo', pv >= a && pv <= b);
    indice.classList.toggle('activo', pv > 0.11 && pv < 0.85);
    [...indice.children].forEach((li, i) => {
      const [, a, b] = pasos[i + 1];
      li.style.setProperty('--p', lim((pv - a) / (b - a)));
      li.classList.toggle('activo', pv >= a && pv <= b);
    });
    viaje.style.setProperty('--pulpa-luz', lim((pv - 0.55) / 0.08) - lim((pv - 0.82) / 0.05));

    tornillo.dibujar(Math.round(lim(pi / 0.5) * (tornillo.total - 1)));
    partes.forEach((li, i) => li.classList.toggle('activo', pi >= [0, 0.17, 0.34][i]));
    const q = lim((pi - 0.54) / 0.4) * bloques.length;
    const foco = Math.min(partes.length - 1, Math.floor(q));
    const fin = q > partes.length;
    implante.classList.toggle('resalta', q > 0);
    implante.classList.toggle('completo', fin);
    implante.dataset.foco = q > 0 && !fin ? foco : '';
    partes.forEach((li, i) => li.classList.toggle('foco', q > 0 && i === foco));
    bloques.forEach((ps, i) => ps.forEach((s, n) => s.classList.toggle('on', (q - i) * 1.25 > (n + 0.5) / ps.length)));

    const m = macro.getBoundingClientRect();
    macro.style.setProperty('--ver', lim((innerHeight * 0.95 - m.top) / (innerHeight * 0.8)));
    implante.style.setProperty('--ver', lim((innerHeight - implante.getBoundingClientRect().top) / (innerHeight * 0.85)));

    if (pv !== mv || pi !== mi) requestAnimationFrame(cuadro);
    else activo = false;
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
  mover();
})();
