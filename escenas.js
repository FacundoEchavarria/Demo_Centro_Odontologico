// Las piezas 3D son secuencias de imágenes: el scroll elige qué cuadro se ve.
(() => {
  const anima = document.documentElement.classList.contains('anima');
  const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const interpolar = (x, xs, ys) => {
    const i = Math.max(1, xs.findIndex((v) => x <= v));
    if (x >= xs.at(-1)) return ys.at(-1);
    return ys[i - 1] + ((ys[i] - ys[i - 1]) * (x - xs[i - 1])) / (xs[i] - xs[i - 1]);
  };

  function pieza(seccion, fijo) {
    const canvas = seccion.querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const { cuadros, total } = canvas.dataset;
    const imgs = [];
    let pedido = fijo;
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
      await cargar(fijo);
      seccion.classList.add('lista');
      if (!anima) return;
      for (const paso of [12, 4, 1]) {
        const tanda = [];
        for (let i = 0; i < total; i += paso) tanda.push(cargar(i));
        await Promise.all(tanda);
      }
    }
    return { dibujar, cargarTodo, total: Number(total) };
  }

  const viaje = document.getElementById('viaje');
  const implante = document.getElementById('implante');
  const muela = pieza(viaje, 0);
  const tornillo = pieza(implante, anima ? 0 : 59);
  muela.cargarTodo();
  new IntersectionObserver((es, ob) => {
    if (es.some((x) => x.isIntersecting)) { ob.disconnect(); tornillo.cargarTodo(); }
  }, { rootMargin: '200% 0px' }).observe(implante);
  if (!anima) return;

  const pasos = [
    [viaje.querySelector('.inicio'), null, -1, 0.1],
    [viaje.querySelector('.c1'), viaje.querySelector('.p1'), 0.21, 0.37],
    [viaje.querySelector('.c2'), viaje.querySelector('.p2'), 0.41, 0.55],
    [viaje.querySelector('.c3'), viaje.querySelector('.p3'), 0.61, 0.77],
    [viaje.querySelector('.cierre'), null, 0.88, 2],
  ];
  const partes = [...implante.querySelectorAll('li')];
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
    // Suavizado por tiempo: tarda lo mismo en pantallas rápidas y lentas.
    const k = 1 - Math.exp(-Math.min(ahora - antes, 100) / 90);
    antes = ahora;
    const mv = avance(viaje);
    const mi = avance(implante);
    pv += (mv - pv) * k;
    pi += (mi - pi) * k;
    if (Math.abs(mv - pv) < 0.0004) pv = mv;
    if (Math.abs(mi - pi) < 0.0004) pi = mi;

    const u = interpolar(pv, [0, 0.21, 0.37, 0.41, 0.55, 0.62, 0.77, 0.9, 1], [0, 0.3, 0.38, 0.4, 0.46, 0.62, 0.71, 0.97, 1]);
    muela.dibujar(Math.round(u * (muela.total - 1)));
    for (const [texto, punto, a, b] of pasos) {
      const on = pv >= a && pv <= b;
      texto.classList.toggle('activo', on);
      punto?.classList.toggle('activo', on);
    }
    viaje.style.setProperty('--pulpa-luz', lim((pv - 0.55) / 0.08) - lim((pv - 0.77) / 0.1));

    tornillo.dibujar(Math.round(lim(pi / 0.9) * (tornillo.total - 1)));
    partes.forEach((li, i) => li.classList.toggle('activo', pi >= [0, 0.3, 0.6][i]));

    const m = macro.getBoundingClientRect();
    macro.style.setProperty('--ver', lim((innerHeight - m.top) / (innerHeight * 0.85)));

    if (pv !== mv || pi !== mi) requestAnimationFrame(cuadro);
    else activo = false;
  }
  const mover = () => { if (!activo) { activo = true; antes = performance.now(); requestAnimationFrame(cuadro); } };
  addEventListener('scroll', mover, { passive: true });
  addEventListener('resize', mover);
  mover();
})();
