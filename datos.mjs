// Todo lo que cambia de un consultorio a otro está acá.
// Después de editar: node generar.mjs

export default {
  // true: muestra el aviso de demostración, las notas y evita que Google la indexe.
  esDemo: true,

  nombre: 'Azahar',
  rubro: 'Odontología',
  zona: 'Yerba Buena, Tucumán',
  calle: 'Calle de Ejemplo',
  numero: '123',
  mapa: 'https://www.google.com/maps/search/?api=1&query=Yerba+Buena%2C+Tucum%C3%A1n',
  horarios: [
    ['Lunes a viernes', '9 a 13 y 16 a 20'],
    ['Sábados y domingos', 'Cerrado'],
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
    { nombre: 'Esmalte', texto: 'Es la capa que protege al diente. No vuelve a crecer, por eso los controles y la limpieza hacen tanta diferencia.' },
    { nombre: 'Dentina', texto: 'Está debajo del esmalte. Cuando una caries llega hasta acá, suele aparecer la sensibilidad. A tiempo, se resuelve con un arreglo.' },
    { nombre: 'Pulpa', texto: 'Es la parte viva, con nervios y vasos. Si se infecta, un tratamiento de conducto puede calmar el dolor y salvar la pieza.' },
  ],
  cierre: 'Contanos qué te pasa y vemos juntos cómo resolverlo.',

  motivos: [
    { id: 'dolor', texto: 'Me duele', mensaje: 'Me duele un diente o una muela' },
    { id: 'rotura', texto: 'Se me rompió', mensaje: 'Se me rompió un diente o un arreglo' },
    { id: 'control', texto: 'Control y limpieza', mensaje: 'Control y limpieza' },
    { id: 'alinear', texto: 'Quiero alinearlos', mensaje: 'Quiero alinear los dientes' },
    { id: 'falta', texto: 'Me falta una pieza', mensaje: 'Me falta un diente y quiero ver opciones' },
    { id: 'estetica', texto: 'Quiero que se vean mejor', mensaje: 'Quiero mejorar cómo se ven mis dientes' },
    { id: 'chicos', texto: 'Es para mi hijo o hija', mensaje: 'El turno es para mi hijo o hija' },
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

  tratamientos: [
    ['Control y limpieza', 'Revisamos dientes y encías, y sacamos el sarro que el cepillo no puede.'],
    ['Arreglos', 'Tratamos la caries y reconstruimos el diente con un material de su mismo color.'],
    ['Tratamiento de conducto', 'Limpiamos la muela por dentro para tratar la infección y poder conservarla.'],
    ['Ortodoncia', 'Brackets o alineadores transparentes. Vemos juntos cuál te conviene.'],
    ['Implantes y prótesis', 'Reemplazamos los dientes que faltan, con opciones fijas o removibles.'],
    ['Odontología para chicos', 'Primeras visitas con tiempo, para que conozcan el consultorio sin miedo.'],
  ],

  primeraVisita: [
    ['Charlamos', 'Nos contás qué te molesta, qué medicación tomás y si te da impresión venir al dentista.'],
    ['Revisamos', 'Miramos dientes y encías. Si hace falta una radiografía, te explicamos para qué.'],
    ['Te damos un plan', 'Salís sabiendo qué conviene hacer, en qué orden y cuánto cuesta. Vos decidís cuándo seguir.'],
  ],

  equipo: [
    { nombre: 'Dra. Ana Ejemplo', area: 'Odontología general y conductos' },
    { nombre: 'Dr. Luis Muestra', area: 'Implantes y prótesis' },
    { nombre: 'Dra. Paz Modelo', area: 'Ortodoncia y chicos' },
  ],

  obrasSociales: ['Subsidio de Salud', 'OSDE', 'Swiss Medical', 'Sancor Salud', 'Medifé', 'Galeno'],
  obrasActualizado: 'diciembre de 2026',

  preguntas: [
    ['¿Cuánto cuesta la consulta?', 'Te pasamos el valor actualizado por WhatsApp cuando pedís el turno. El costo de cada tratamiento te lo damos por escrito después de revisarte.'],
    ['¿Atienden urgencias?', 'Sí. Elegí “Me duele” o “Se me rompió” y te buscamos el primer lugar libre dentro del horario de atención.'],
    ['¿Qué llevo a la primera visita?', 'DNI, credencial de la obra social si tenés y radiografías anteriores, si las conservás.'],
    ['¿Y si no puedo ir al turno?', 'Avisanos por WhatsApp apenas lo sepas. Te damos otro día y ese lugar le sirve a otra persona.'],
  ],
};
