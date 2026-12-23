const form = document.getElementById('pedido');
const mensaje = document.getElementById('mensaje');
const listo = document.getElementById('listo');
const campoObra = document.getElementById('campo-obra');
const urgencia = document.getElementById('urgencia');

const valor = (n) => (new FormData(form).get(n) || '').toString().trim();

function cobertura() {
  if (valor('cobertura') !== 'obra') return valor('cobertura');
  const obra = valor('obra');
  return obra === 'Otra' ? 'Otra obra social o prepaga' : obra;
}

const pasos = { motivo: () => valor('motivo'), cobertura, horario: () => valor('horario') };

const texto = (vacio) =>
  [
    'Hola, quiero pedir un turno.',
    `Motivo: ${pasos.motivo() || vacio}`,
    `Cobertura: ${pasos.cobertura() || vacio}`,
    `Horario: ${pasos.horario() || vacio}`,
  ].join('\n');

const grupo = (paso) => form.querySelector(`[data-paso="${paso}"]`);
const faltaObra = () => valor('cobertura') === 'obra' && !valor('obra');
const marcarError = (paso, si) => {
  grupo(paso).querySelector('.error').hidden = !(si && !(paso === 'cobertura' && faltaObra()));
  if (paso === 'cobertura') campoObra.querySelector('.error').hidden = !(si && faltaObra());
};

function actualizar() {
  const motivo = form.querySelector('[name=motivo]:checked')?.dataset.id;
  campoObra.hidden = valor('cobertura') !== 'obra';
  urgencia.hidden = motivo !== 'dolor';
  mensaje.textContent = texto('…');
  listo.textContent = 'Se abre WhatsApp con el mensaje ya escrito.';
  for (const paso in pasos) if (pasos[paso]()) marcarError(paso, false);
}

form.addEventListener('change', actualizar);

form.addEventListener('submit', (ev) => {
  ev.preventDefault();
  const faltan = Object.keys(pasos).filter((p) => !pasos[p]());
  Object.keys(pasos).forEach((p) => marcarError(p, faltan.includes(p)));
  if (faltan.length) {
    const donde = faltan[0] === 'cobertura' && faltaObra() ? campoObra : grupo(faltan[0]);
    donde.querySelector('input').focus();
    return;
  }
  const url = `https://wa.me/${form.dataset.whatsapp}?text=${encodeURIComponent(texto(''))}`;
  window.open(url, '_blank', 'noopener');
  const enlace = Object.assign(document.createElement('a'), { href: url, target: '_blank', rel: 'noopener', textContent: 'Abrilo desde acá' });
  listo.replaceChildren('¿No se abrió WhatsApp? ', enlace, '.');
});

// En el celular, la barra aparece después de la portada y se oculta sobre el formulario.
const barra = document.getElementById('barra');
const verBarra = () => {
  const r = form.getBoundingClientRect();
  barra.classList.toggle('visible', scrollY > innerHeight * 0.6 && (r.top > innerHeight || r.bottom < 0));
};
addEventListener('scroll', verBarra, { passive: true });
verBarra();

actualizar();

// Las cartas de tratamientos y los logos completan el pedido y llevan al formulario.
const elegir = (campo) => {
  campo.checked = true;
  actualizar();
};
for (const a of document.querySelectorAll('[data-motivo]')) {
  a.addEventListener('click', () => elegir(form.querySelector(`[data-id="${a.dataset.motivo}"]`)));
}
for (const a of document.querySelectorAll('[data-obra]')) {
  a.addEventListener('click', () => {
    form.obra.value = a.dataset.obra;
    elegir(form.querySelector('[name=cobertura][value=obra]'));
  });
}
