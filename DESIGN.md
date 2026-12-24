# Diseño de Marfil

**Idea:** mostrar el diente por dentro, como lo explicaría un odontólogo. Una muela 3D se abre con el scroll y un implante se arma pieza por pieza.

- **Colores:** petróleo profundo, celeste hielo y blanco, con turquesa claro para los botones. El coral se usa solo para la pulpa, el dolor y las urgencias.
- **Tipografía:** Funnel Display, liviana para títulos y enorme para el nombre y las capas del diente, y Funnel Sans para el resto, guardadas en `fuentes/`.
- **Formas:** esquinas de 4 px, líneas finas y secciones de ancho completo. Los tratamientos van en seis paneles que se abren con el mouse, al tocarlos o con el teclado, nunca con el scroll. Entre secciones no van ondas: bordes rectos o esquinas redondeadas donde una sección se apoya sobre la anterior. Sombra solo en el chat y el marcador del mapa.
- **Movimiento:** cuatro momentos. La muela que se abre, el primer plano que se agranda, los paneles de tratamientos y el implante que se arma y después enciende su texto. En las demás secciones el movimiento es suave: objetos que flotan, la línea de la primera visita que avanza y las preguntas que se abren.
- **Movimiento reducido:** si la persona lo pidió en su sistema, o si la pantalla es muy baja (celular acostado, zoom), la página se muestra completa y sin escenas fijas.
- **Navegación:** en pantallas anchas la cabecera vuelve al subir. En el celular el menú está en la barra de abajo, para no tapar las escenas fijas.
- **Celular (hasta 640 px):** el pedido de turno va de a una pregunta y pasa solo a la siguiente; las etiquetas de arriba permiten volver. Solo la muela y el implante quedan fijos al bajar: el resto se recorre normal.
- **WhatsApp:** el verde y el logo se usan solo en los botones y títulos que abren WhatsApp.
- **Logos de obras sociales:** en `logos/`, tomados de los sitios de cada marca y sobre fondo blanco.
- **Mapa:** calles reales de OpenStreetMap con los colores del sitio. No quitar el crédito.
- **3D:** modelos propios hechos con Blender. Los archivos para volver a generarlos están en `3d/` y los cuadros listos en `cuadros/`.
- **Evitar:** fotos de archivo, colores de juguete y datos inventados.
