# Traspaso: modelos 3D de Marfil

Para quien siga con los modelos, sea una persona u otra sesión de Claude. Escrito el 23/12/2026 y actualizado el mismo día, después de rehacer los modelos.

## Lo esencial

- Los modelos **no se dibujaron a mano**: los generan scripts de Python dentro de Blender. Para cambiar una forma se edita el script y se vuelve a renderizar.
- La página **no carga 3D en vivo**: muestra imágenes WebP con fondo transparente. El scroll elige la posición y `escenas.js` mezcla los dos cuadros vecinos para que no se vean saltos.
- El archivo `muela.blend` no está en el repositorio (se regenera). `modelo.py` lo rehace en unos 25 segundos.
- Los retratos del equipo no se tocaron: sus imágenes son las originales y su función usa la luz original.

## Qué hay y de dónde sale

| Imagen en la página | Script | Dónde se usa |
|---|---|---|
| `cuadros/muela/000` a `178` | `escena.py` | Portada: la muela que se abre |
| `cuadros/implante/000` a `118` | `implante.py` | "Un diente nuevo, pieza por pieza" |
| `cuadros/macro.webp` | `macro.py` | Primer plano del esmalte |
| `objetos/limpieza`, `arreglo`, `chicos`, `ortodoncia` | `objetos.py` | Tratamientos y motivos del turno |
| `objetos/charla`, `espejo`, `plan` | `objetos.py` | Primera visita (`espejo`, también en motivos) |
| `objetos/ana`, `luis`, `paz` | `objetos.py` | Equipo |
| `objetos/conducto` | Copia de `muela/112` | Tratamientos y motivos |
| `objetos/implante` | Copia de `implante/068` | Tratamientos y motivos |

Si cambian la muela o el implante, hay que volver a hacer esas dos copias.

## Qué hace cada archivo

- `modelo.py`: crea la muela (esmalte, dentina y pulpa), la corona maciza del implante y el diente de leche, y guarda `muela.blend`, sin materiales ni luces. Las cúspides se cambian en `CUSP`: posición y altura de cada una. También marca los surcos en el atributo `surco`, que les da el tono tostado.
- `escena.py`: materiales, luces, cámara y animación de la muela. **Los demás scripts leen partes de este archivo**, así que un cambio de luz o de material afecta a todos.
- `implante.py`: tornillo, pilar y corona (la corona es el objeto `corona` de `modelo.py`).
- `macro.py`: primer plano con fondo desenfocado.
- `objetos.py`: una función por objeto, con el mismo nombre que su imagen. Los retratos usan otra luz: van en una corrida aparte de los demás.
- `a_webp.py`: pasa a WebP todas las imágenes, que salen en PNG, y suaviza la transparencia del vidrio para que pesen menos.

`implante.py`, `macro.py` y `objetos.py` cortan el texto de `escena.py` en `N=179`, `S.render.engine='CYCLES'`, `if modo==` y `for f in fs:`. No cambiar esas líneas sin ajustar los otros tres.

## Cómo regenerarlos

Hace falta Blender 5.3. Trabajar en una carpeta aparte, para no pisar las imágenes de la página. Desde la carpeta de la demo, en PowerShell:

```powershell
$B = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$T = "$env:TEMP\marfil3d"
New-Item -ItemType Directory -Force "$T\f", "$T\o", "$T\web", "$T\webf" | Out-Null
Copy-Item 3d\*.py $T
& $B -b --python "$T\modelo.py" -- $T
```

Pruebas rápidas (1 o 2 segundos por imagen):

```powershell
& $B -b "$T\muela.blend" --python "$T\escena.py" -- $T prueba "0,60,112"
& $B -b "$T\muela.blend" --python "$T\implante.py" -- $T prueba "0,68,118"
& $B -b "$T\muela.blend" --python "$T\objetos.py" -- $T prueba "charla,plan"
```

Versión final. El segundo número no se incluye: `0 179` hace los cuadros 0 a 178. Un tercer número opcional es el salto: `1 179 2` hace solo los impares.

```powershell
& $B -b "$T\muela.blend" --python "$T\escena.py" -- $T final 0 179
& $B -b "$T\muela.blend" --python "$T\implante.py" -- $T final 0 119
& $B -b "$T\muela.blend" --python "$T\macro.py" -- $T
& $B -b "$T\muela.blend" --python "$T\objetos.py" -- $T final "limpieza,arreglo,ortodoncia,chicos,charla,espejo,plan"
& $B -b --python "$T\a_webp.py" -- "$T\o" "$T\web"
& $B -b --python "$T\a_webp.py" -- "$T\f" "$T\webf" 72
```

Tiempos medidos con una Radeon RX 6700 XT: unos 4 a 10 segundos por cuadro, según qué más use la placa.

Dónde queda cada cosa y a dónde se copia:

| Resultado | Destino |
|---|---|
| `webf\000.webp` a `webf\178.webp` | `cuadros\muela\` |
| `webf\i000.webp` a `webf\i118.webp` | `cuadros\implante\`, **sin la "i"** del nombre |
| `webf\macro.webp` | `cuadros\` |
| `web\*.webp` | `cuadros\objetos\` |

## Verlos armados en Blender

`muela.blend` se abre gris y sin luces. Para guardar una copia con materiales, luces y cámara:

```powershell
$copia = "import bpy, os; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(r'$T', 'muela-armada.blend'))"
& $B -b "$T\muela.blend" --python "$T\escena.py" --python-expr $copia -- $T prueba 112
```

Con `implante.py` y otro nombre de archivo funciona igual. Lo que se cambie a mano en esas copias **no vuelve a los scripts**.

## Valores para tocar

- **Movimiento:** la función `pose` de `escena.py` y de `implante.py`.
- **Esmalte:** `esmalte(...)` en `escena.py`. Los colores van del cuello a la punta.
- **Colores de los objetos:** `PETRO`, `TURQ`, `BLANCO`, `CORAL` y `GOMA`, al principio de `objetos.py`. Son valores lineales de Blender, no hexadecimales de la web.
- **Personajes:** piel, pelo, ropa y peinado, en `ana()`, `luis()` y `paz()`.
- **Dientes de la ortodoncia:** la lista de `ortodoncia()`: tipo, ancho, alto, raíz, posición, giro e inclinación.

## Qué revisar en la página si cambia un modelo

- **Versión:** el `?v=2` de `escenas.js`. Hay que subirlo cada vez que cambian los cuadros, para que nadie vea mezclados los nuevos y los guardados.
- **Cantidad de cuadros:** `data-total` en `generar.mjs`. En el implante, también el `118` de `escenas.js`.
- **Ritmo:** `RITMO_MUELA` y `RITMO_IMPLANTE` en `escenas.js` relacionan el scroll con los cuadros.
- **Puntos sobre las capas:** `.p1`, `.p2` y `.p3` en `estilos.css`. Dependen de la cámara.
- **Pieza iluminada del implante:** los porcentajes de `.implante[data-foco="…"]` en `estilos.css`. Dependen del último cuadro.
- **Tamaño:** 760 × 950 la muela y el implante, 1000 × 1000 los objetos, 1500 × 1200 el primer plano. Si cambian los objetos, ver `medidas` en `generar.mjs`.

Después de editar `generar.mjs`, ejecutar `node generar.mjs`.

## Decisiones tomadas

- **No cambiar los modelos de los profesionales** (pedido expreso). Para volver a hacerlos: `final "ana,luis,paz"`, sin otros objetos en la lista.
- La ortodoncia **no** es una dentadura completa (pedido expreso): son tres dientes sueltos con raíz, brackets y arco, para que combine con el resto.
- El pilar del implante es dorado para que se distinga del tornillo y de la corona. Es un acabado que existe (nitruro de titanio).
- En `espejo`, el reflejo es real: el espejo está orientado para mostrar la muela.
- El rojo coral se reserva para la pulpa y el dolor. En `plan` marca un solo ítem.
- Todos los modelos son propios: no hay archivos de terceros ni licencias pendientes.

## Límites conocidos

- La placa de video está escrita a mano: `escena.py` usa HIP (AMD) y busca `6700` en el nombre. En otra computadora hay que cambiar `compute_device_type` (`OPTIX` o `CUDA` en NVIDIA) y ese texto. No se probó en otro equipo.
- Las formas son ilustrativas. No las revisó un odontólogo.
- El mango del cepillo y el del espejo salen del cuadro. En la tarjeta de limpieza, el corte se disimula con un degradado en `estilos.css`.
- Muela e implante suman unos 6 MB en 298 imágenes. Para bajar el peso, lo primero es probar menos cuadros o menos calidad (el `72` de `a_webp.py`).
- Blender avisa que `use_nodes` desaparece en la versión 6.0. En la 5.3 funciona; al actualizar habrá que quitar esas asignaciones.
