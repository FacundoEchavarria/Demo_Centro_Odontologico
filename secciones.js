(() => {
  const mueve = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  const quieta = () => !document.documentElement.classList.contains('anima');

  // Preguntas: se abren y se cierran con una transición de altura.
  if (mueve) {
    for (const d of document.querySelectorAll('details')) {
      const titulo = d.querySelector('summary');
      const texto = d.querySelector('p');
      let enCurso;
      titulo.addEventListener('click', (ev) => {
        ev.preventDefault();
        const desde = d.offsetHeight;
        const abrir = !d.open || d.classList.contains('cerrando');
        enCurso?.cancel();
        d.classList.toggle('cerrando', !abrir);
        if (abrir) d.open = true;
        const borde = d.offsetHeight - d.clientHeight;
        const hasta = titulo.offsetHeight + borde + (abrir ? texto.offsetHeight : 0);
        const opciones = { duration: abrir ? 520 : 380, easing: 'cubic-bezier(.16, 1, .3, 1)' };
        if (abrir) texto.animate({ opacity: [0, 1], transform: ['translateY(-.5rem)', 'none'] }, opciones);
        const esta = d.animate({ height: [`${desde}px`, `${hasta}px`] }, opciones);
        enCurso = esta;
        esta.onfinish = () => {
          if (!abrir) d.open = false;
          d.classList.remove('cerrando');
        };
      });
    }
  }

  // Tratamientos: el panel se abre al pasar el mouse, al tocarlo o con el teclado. El scroll no lo cambia.
  const paneles = [...document.querySelectorAll('.panel')];
  const abrir = (panel) => {
    // Si al abrirse queda cortado arriba, la página acompaña.
    if (!panel.classList.contains('activo') && matchMedia('(max-width: 640px)').matches) {
      panel.addEventListener('transitionend', () => panel.scrollIntoView({ block: 'nearest' }), { once: true });
    }
    for (const li of paneles) {
      li.classList.toggle('activo', li === panel);
      li.querySelector('.lomo').setAttribute('aria-expanded', li === panel);
    }
  };
  let espera;
  let ultimo = '';
  for (const li of paneles) {
    li.querySelector('.lomo').addEventListener('click', () => {
      clearTimeout(espera);
      abrir(li);
    });
    li.addEventListener('pointermove', (ev) => {
      // Al bajar la página el navegador avisa aunque el mouse esté quieto: solo cuenta si se movió.
      const lugar = `${ev.screenX},${ev.screenY}`;
      if (ev.pointerType !== 'mouse' || lugar === ultimo) return;
      ultimo = lugar;
      clearTimeout(espera);
      if (!li.classList.contains('activo')) espera = setTimeout(abrir, 70, li);
    });
    li.addEventListener('pointerleave', () => clearTimeout(espera));
  }
  addEventListener('pointermove', (ev) => { ultimo = `${ev.screenX},${ev.screenY}`; }, { passive: true });

  if (!mueve) return;
  const lim = (x) => Math.min(1, Math.max(0, x));

  // Primera visita: la sección queda fija mientras los tres pasos aparecen de a uno.
  const visita = document.querySelector('.visita');
  const lista = visita.querySelector('ol');
  const fijo = visita.querySelector('.fijo');
  const pasos = [...lista.children];
  const suelta = matchMedia('(max-width: 640px)'); // en el celular no queda fija: avanza con la página

  // Pie: queda debajo de la página y se descubre al llegar al final; el nombre sube letra por letra.
  const pie = document.querySelector('.pie');
  const letras = [...pie.querySelectorAll('.pie-nombre span')];
  pie.addEventListener('focusin', () => quieta() || scrollTo({ top: document.documentElement.scrollHeight }));

  let antesPie = 1;
  const avanzar = () => {
    if (quieta()) {
      lista.style.removeProperty('--avance');
      letras.forEach((l) => l.style.removeProperty('transform'));
      return;
    }
    const r = visita.getBoundingClientRect();
    const altoPie = Math.min(pie.offsetHeight, innerHeight);
    const falta = document.documentElement.scrollHeight - innerHeight - scrollY;
    const rl = lista.getBoundingClientRect();
    const p = suelta.matches ? lim((innerHeight * 0.8 - rl.top) / rl.height) : lim(-r.top / (r.height - fijo.offsetHeight) / 0.85);
    lista.style.setProperty('--avance', p);
    pasos.forEach((li, i) => li.classList.toggle('activo', i || suelta.matches ? p > i / pasos.length : r.top < innerHeight * 0.35));

    const q = lim(1 - falta / altoPie);
    if (!q && !antesPie) return;
    antesPie = q;
    letras.forEach((l, i) => {
      const x = lim((q - 0.3 - i * 0.07) / 0.35);
      l.style.transform = `translateY(${((1 - x) ** 3 * 105).toFixed(2)}%)`;
    });
  };
  addEventListener('scroll', avanzar, { passive: true });
  addEventListener('resize', avanzar);
  avanzar();
})();
