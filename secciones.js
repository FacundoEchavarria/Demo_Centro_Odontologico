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

  // Tratamientos: el scroll abre un panel por vez. Tocar uno lleva hasta él.
  const carrusel = document.querySelector('.carrusel');
  const paneles = [...carrusel.querySelectorAll('.panel')];
  if (mueve) {
    const recorrido = () => carrusel.offsetHeight - innerHeight;
    const abrir = () => {
      const p = Math.min(0.999, Math.max(0, -carrusel.getBoundingClientRect().top / recorrido()));
      const n = Math.floor(p * paneles.length);
      if (paneles[n].classList.contains('activo')) return;
      paneles.forEach((li, i) => {
        li.classList.toggle('activo', i === n);
        li.querySelector('.lomo').setAttribute('aria-expanded', i === n);
      });
    };
    paneles.forEach((li, i) => li.querySelector('.lomo').addEventListener('click', () => {
      scrollTo({ top: carrusel.getBoundingClientRect().top + scrollY + (recorrido() * (i + 0.5)) / paneles.length });
    }));
    addEventListener('scroll', abrir, { passive: true });
    addEventListener('resize', abrir);
    abrir();
  }

  if (!mueve) return;
  const lim = (x) => Math.min(1, Math.max(0, x));

  // Primera visita: la sección queda fija mientras los tres pasos aparecen de a uno.
  const visita = document.querySelector('.visita');
  const lista = visita.querySelector('ol');
  const pasos = [...lista.children];

  // Pie: queda debajo de la página y se descubre al llegar al final; el nombre sube letra por letra.
  const pie = document.querySelector('.pie');
  const letras = [...pie.querySelectorAll('.pie-nombre span')];
  pie.addEventListener('focusin', () => quieta() || scrollTo({ top: document.documentElement.scrollHeight }));

  const avanzar = () => {
    if (quieta()) {
      lista.style.removeProperty('--avance');
      letras.forEach((l) => l.style.removeProperty('transform'));
      return;
    }
    const r = visita.getBoundingClientRect();
    const p = lim(-r.top / (r.height - innerHeight) / 0.85);
    lista.style.setProperty('--avance', p);
    pasos.forEach((li, i) => li.classList.toggle('activo', i ? p >= i / pasos.length : r.top < innerHeight * 0.35));

    const falta = document.documentElement.scrollHeight - innerHeight - scrollY;
    const q = lim(1 - falta / Math.min(pie.offsetHeight, innerHeight));
    letras.forEach((l, i) => {
      const x = lim((q - 0.3 - i * 0.07) / 0.35);
      l.style.transform = `translateY(${((1 - x) ** 3 * 105).toFixed(2)}%)`;
    });
  };
  addEventListener('scroll', avanzar, { passive: true });
  addEventListener('resize', avanzar);
  avanzar();
})();
