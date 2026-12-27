# Marfil Centro Odontológico (demo)

Landing de demostración para un consultorio odontológico. El consultorio, el equipo y los datos son ficticios.

- Para verla: abrir `index.html` en el navegador.
- Para cambiar textos, colores o datos: editar `datos.mjs` y ejecutar `node generar.mjs`.
- Si cambia la dirección: actualizar `ubicacion` en `datos.mjs`, ejecutar `node mapa.mjs` y después `node generar.mjs`.
- `compartir.jpg` (1200 × 630) es la imagen que aparece al mandar el enlace por WhatsApp o redes. Para otro consultorio, reemplazarla y cambiar `sitio` en `datos.mjs`.
- `cuadros/` tiene las animaciones 3D ya listas y `3d/`, los archivos de Blender para volver a generarlas.

## Publicar en Cloudflare

Desde esta carpeta:

1. Solo la primera vez: `npx cf@1.4.0 auth login` y aprobar el acceso en el navegador.
2. `npm run publicar`. Arma la carpeta `publico/` y la sube. Al terminar muestra la dirección.

`npm run preparar` arma `publico/` sin subir nada. El nombre del proyecto en Cloudflare es el `name` de `package.json`.
Mientras `esDemo` esté activo en `datos.mjs`, la página les pide a los buscadores que no la muestren.
