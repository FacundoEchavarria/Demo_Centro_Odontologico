(() => {
  const anima = document.documentElement.classList.contains('anima');

  // Preguntas: se abren y se cierran con una transición de altura.
  if (anima) {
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
  if (anima) {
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

  // Primera visita: la línea avanza con el scroll y enciende cada paso.
  const lista = document.querySelector('.visita ol');
  if (!anima) return;
  const pasos = [...lista.children];
  const avanzar = () => {
    const r = lista.getBoundingClientRect();
    const vertical = pasos[1].offsetLeft === pasos[0].offsetLeft;
    const largo = vertical ? r.height : innerHeight * 0.5;
    const p = Math.min(1, Math.max(0, (innerHeight * (vertical ? 0.62 : 0.8) - r.top) / largo));
    lista.style.setProperty('--avance', p);
    pasos.forEach((li, i) => {
      const donde = vertical ? li.offsetTop / lista.offsetHeight : li.offsetLeft / lista.offsetWidth;
      li.classList.toggle('activo', p > donde + 0.01);
    });
  };
  addEventListener('scroll', avanzar, { passive: true });
  addEventListener('resize', avanzar);
  avanzar();
})();
