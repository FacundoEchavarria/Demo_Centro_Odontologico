// Todo lo que cambia de un consultorio a otro está acá.
// Después de editar: node generar.mjs

export default {
  // true: muestra el aviso de demostración, las notas y evita que Google la indexe.
  esDemo: true,

  // Dirección publicada, sin barra final. WhatsApp y las redes la necesitan para mostrar compartir.jpg.
  sitio: 'https://marfil-odontologia.facundoechavarria.workers.dev',

  nombre: 'Marfil',
  rubro: 'Centro Odontológico',
  zona: 'Yerba Buena, Tucumán',
  // La avenida es real; la altura es de ejemplo.
  calle: 'Av. Aconquija',
  numero: '2250',
  mapa: 'https://www.google.com/maps/search/?api=1&query=Av.+Aconquija+2250%2C+Yerba+Buena%2C+Tucum%C3%A1n',
  ubicacion: { lat: -26.81141, lon: -65.30365 }, // si cambia: node mapa.mjs
  horarios: [
    { dias: 'Lunes a viernes', turnos: ['9 a 13', '16 a 20'] },
    { dias: 'Sábados y domingos', turnos: ['Cerrado'] },
  ],

  // Solo números, con código de país: 549381XXXXXXX.
  // Vacío: WhatsApp se abre y deja elegir a quién mandar el mensaje.
  whatsapp: '',

  colores: {
    profundo: '#082B35', // fondo oscuro y texto
    medio: '#11495A',
    hielo: '#EDF4F5', // fondo claro
    accion: '#86E0D8', // botones sobre fondo oscuro; siempre con texto oscuro
    pulpa: '#FF7A66', // solo para dolor y urgencias
  },

  titulo: 'Cuidamos tus dientes por dentro y por fuera.',
  bajada: 'Consultorio odontológico en Yerba Buena, para toda la familia.',

  // Textos que acompañan a la muela 3D mientras se abre.
  capas: [
    { nombre: 'Esmalte', texto: 'Es la capa que protege al diente. No vuelve a crecer, por eso los controles y la limpieza hacen tanta diferencia.', senti: 'Nada. No tiene nervios, así que una caries puede empezar sin avisar.', hacemos: 'Control, limpieza y flúor.' },
    { nombre: 'Dentina', texto: 'Está debajo del esmalte. Cuando una caries llega hasta acá, suele aparecer la sensibilidad. A tiempo, se resuelve con un arreglo.', senti: 'Molestia con lo frío, lo caliente o lo dulce.', hacemos: 'Un arreglo del mismo color del diente.' },
    { nombre: 'Pulpa', texto: 'Es la parte viva, con nervios y vasos. Si se infecta, un tratamiento de conducto puede calmar el dolor y salvar la pieza.', senti: 'Dolor fuerte, que a veces aparece solo o de noche.', hacemos: 'Tratamiento de conducto.' },
  ],
  cierre: 'Contanos qué te pasa y vemos juntos cómo resolverlo.',

  motivos: [
    { id: 'dolor', texto: 'Me duele', mensaje: 'Me duele un diente o una muela', detalle: 'Dolor al morder, con frío o de golpe', imagen: 'conducto' },
    { id: 'rotura', texto: 'Se me rompió', mensaje: 'Se me rompió un diente o un arreglo', detalle: 'Un diente, una muela o un arreglo', imagen: 'arreglo' },
    { id: 'control', texto: 'Control y limpieza', mensaje: 'Control y limpieza', detalle: 'Para revisar y sacar el sarro', imagen: 'limpieza' },
    { id: 'alinear', texto: 'Quiero alinearlos', mensaje: 'Quiero alinear los dientes', detalle: 'Con brackets o alineadores', imagen: 'ortodoncia' },
    { id: 'falta', texto: 'Me falta una pieza', mensaje: 'Me falta un diente y quiero ver opciones', detalle: 'Implantes o prótesis', imagen: 'implante' },
    { id: 'estetica', texto: 'Quiero que se vean mejor', mensaje: 'Quiero mejorar cómo se ven mis dientes', detalle: 'Color, forma o bordes gastados', imagen: 'espejo' },
    { id: 'chicos', texto: 'Es para mi hijo o hija', mensaje: 'El turno es para mi hijo o hija', detalle: 'Primera visita, control o una urgencia', imagen: 'chicos' },
  ],

  implante: {
    titulo: 'Un diente nuevo, pieza por pieza',
    partes: [
      ['Implante', 'Un tornillo de titanio que ocupa el lugar de la raíz.'],
      ['Pilar', 'La unión entre el implante y el diente nuevo.'],
      ['Corona', 'La parte que se ve, hecha a la medida de tu boca.'],
    ],
    nota: 'Entre una etapa y otra hay un tiempo de cicatrización. En la consulta vemos si es una opción para vos.',
  },

  // imagen: nombre del archivo en cuadros/objetos/
  tratamientos: [
    { nombre: 'Tratamiento de conducto', imagen: 'conducto', motivo: 'dolor', texto: 'Limpiamos la muela por dentro para tratar la infección y poder conservarla.' },
    { nombre: 'Control y limpieza', imagen: 'limpieza', motivo: 'control', texto: 'Revisamos dientes y encías, y sacamos el sarro que el cepillo no puede.' },
    { nombre: 'Arreglos', imagen: 'arreglo', motivo: 'rotura', texto: 'Tratamos la caries y reconstruimos el diente con un material de su mismo color.' },
    { nombre: 'Implantes y prótesis', imagen: 'implante', motivo: 'falta', texto: 'Reemplazamos los dientes que faltan, con opciones fijas o removibles.' },
    { nombre: 'Odontología para chicos', imagen: 'chicos', motivo: 'chicos', texto: 'Primeras visitas con tiempo, para que conozcan el consultorio sin miedo.' },
    { nombre: 'Ortodoncia', imagen: 'ortodoncia', motivo: 'alinear', texto: 'Brackets o alineadores transparentes. Vemos juntos cuál te conviene.' },
  ],

  primeraVisita: [
    { nombre: 'Charlamos', imagen: 'charla', texto: 'Nos contás qué te molesta, qué medicación tomás y si te da impresión venir al dentista.' },
    { nombre: 'Revisamos', imagen: 'espejo', texto: 'Miramos dientes y encías. Si hace falta una radiografía, te explicamos para qué.' },
    { nombre: 'Te damos un plan', imagen: 'plan', texto: 'Salís sabiendo qué conviene hacer, en qué orden y cuánto cuesta. Vos decidís cuándo seguir.' },
  ],

  // En un consultorio real, "imagen" es la foto de cada profesional.
  equipo: [
    { nombre: 'Dra. Ana Ejemplo', imagen: 'ana', area: 'Odontología general y conductos', texto: 'Atiende dolores, caries y tratamientos de conducto.' },
    { nombre: 'Dr. Luis Muestra', imagen: 'luis', area: 'Implantes y prótesis', texto: 'Repone piezas que faltan y rehace las que están muy gastadas.' },
    { nombre: 'Dra. Paz Modelo', imagen: 'paz', area: 'Ortodoncia y chicos', texto: 'Alinea dientes y acompaña a los más chicos en sus primeras visitas.' },
  ],

  // logo: archivo en logos/. conNombre: escribe el nombre al lado cuando el logo es solo un símbolo.
  obrasSociales: [
    { nombre: 'Subsidio de Salud', logo: 'ipsst.png' },
    { nombre: 'OSDE', logo: 'osde.png' },
    { nombre: 'Swiss Medical', logo: 'swiss-medical.png', conNombre: true },
    { nombre: 'Sancor Salud', logo: 'sancor-salud.svg' },
    { nombre: 'Medifé', logo: 'medife.svg' },
    { nombre: 'Galeno', logo: 'galeno.png' },
  ],
  obrasActualizado: 'diciembre de 2026',

  preguntas: [
    ['¿Cuánto cuesta la consulta?', 'Te pasamos el valor actualizado por WhatsApp cuando pedís el turno. El costo de cada tratamiento te lo damos por escrito después de revisarte.'],
    ['¿Atienden urgencias?', 'Sí. Elegí “Me duele” o “Se me rompió” y te buscamos el primer lugar libre dentro del horario de atención.'],
    ['¿Qué llevo a la primera visita?', 'DNI, credencial de la obra social si tenés y radiografías anteriores, si las conservás.'],
    ['¿Y si no puedo ir al turno?', 'Avisanos por WhatsApp apenas lo sepas. Te damos otro día y ese lugar le sirve a otra persona.'],
    ['¿Duele?', 'Usamos anestesia local cuando el tratamiento lo necesita y vamos a tu ritmo. Si algo te molesta, levantás la mano y paramos.'],
    ['¿Cuánto dura la primera visita?', 'Calculá unos 40 minutos. Alcanza para charlar, revisarte y contarte qué conviene hacer.'],
    ['¿Desde qué edad atienden chicos?', 'Desde que sale el primer diente. La primera visita es corta y sirve para que conozcan el lugar.'],
    ['¿Cómo puedo pagar?', 'En efectivo, por transferencia o con tarjeta. Si el tratamiento es largo, vemos cómo repartirlo.'],
  ],
};
