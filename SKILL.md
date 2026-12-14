---
name: gelsnap
description: Usa esta habilidad cuando el usuario pida preparar capturas crudas de geles de agarosa, encuadrar pozos y bandas, separar o rotular carriles, comparar un ajuste visual o, cuando se pida expresamente, medir bandas principales con GelGenie.
---

# Preparar geles de agarosa

Trabaja sobre una captura original de un solo gel. Usa [el script de rotulado](scripts/rotular.py) con Python 3.11 o posterior y Pillow 10.1 o posterior. Si `python` no está en el PATH en Codex Desktop, localiza el Python incluido mediante el cargador de dependencias del escritorio.

1. Abre el original y revisa el carril del marcador, los pozos y las bandas débiles. Usa `previsualizar` para obtener reglas en píxeles. Genera la vista con `--espejo` si el marcador está a la derecha. El reflejo horizontal cambia el orden de los carriles de izquierda a derecha. Conserva la orientación cuando el marcador ya está a la izquierda.
2. Define un recorte que conserve todos los pozos útiles y el tramo de migración visible. Endereza solo si se aprecia una inclinación y conserva las coordenadas. Para dos hileras de pozos, prepara un encuadre y un archivo de configuración por hilera. Numera las muestras de cada hilera desde M1 y registra su correspondencia con la captura.
3. Coloca el tipo en el carril del marcador cuando esté documentado o el patrón sea claro frente a una referencia. En la convención LEV, λ presenta una banda única. Para 1 kb y 100 pb coteja el espaciado y la intensidad relativa con las fichas del laboratorio. Usa `por confirmar` cuando el patrón no alcance para identificarlo. Rotula cualquier segundo marcador como tal. Usa M1, M2, M3… para las muestras y respeta los IDs explícitos del usuario. Los nombres M identifican posiciones visuales y no establecen identidades biológicas.
4. Usa `rotular` con una carpeta de salida nueva. Abre la figura y verifica que los rótulos caigan sobre sus pozos, el marcador quede primero y que el recorte conserve las bandas más bajas visibles. Entrega la figura rotulada, el recorte limpio, las tiras por carril y la trazabilidad si el usuario necesita revisarlas.
5. Si se solicita brillo o contraste, lee [Ajuste tonal para presentación](references/ajuste-visual.md). Usa el modo automático con una banda tenue visible y su fondo vecino, o el modo manual para repetir una curva documentada. La comparación alinea ambos paneles y coloca el original arriba. Si el ajuste automático no aporta separación visual sin amplificar demasiado el fondo, entrega el original y el motivo registrado.

6. Si el usuario pide medir intensidad o concentración, sigue la [nota de cuantificación opcional con GelGenie](references/cuantificacion-gelgenie.md). Usa por defecto solo la banda principal de cada carril y añade secundarias a petición expresa.

## Uso del script

```powershell
python scripts/rotular.py previsualizar "gel.JPG" "vista.png" --espejo
python scripts/rotular.py rotular "gel.json" "gel-procesado"
```

El archivo de entrada tiene este formato. Sustituye las coordenadas de ejemplo por las medidas en la captura.

```json
{
  "imagen": "gel.JPG",
  "espejo": true,
  "angulo": 1,
  "recorte": {"centro": [2001, 801], "tamano": [3085, 1067]},
  "material": "PCR",
  "carriles": [
    {"x": 128, "marcador": "1 kb", "pozo_original": 8},
    {"x": 384, "pozo_original": 7},
    {"x": 640, "etiqueta": "Control", "pozo_original": 6}
  ]
}
```

- `imagen` puede ser absoluta o relativa al JSON. `centro` se mide tras aplicar la orientación EXIF y el espejo, y antes de enderezar. `angulo` gira el contenido en grados antihorarios alrededor de ese centro. `tamano` es el ancho y el alto finales en píxeles.
- Cada `x` es el centro del pozo en el **recorte final**, medido desde su borde izquierdo. Anota todos los carriles visibles para que el mapa de orden corresponda a la hilera completa. Las tiras se separan en los puntos medios entre centros consecutivos.
- El campo opcional `pozo_original` conserva en `trazabilidad.json` el número físico del pozo, contando desde 1 de izquierda a derecha en la captura orientada por EXIF, antes del espejo. Si se declara, inclúyelo en todos los carriles. Los números pueden tener saltos y aparecen en orden descendente si hay espejo. Se guardan en `carril_original`, mientras `carril_visible` sigue contando desde 1 en el recorte. Si se omite el campo, se mantiene la numeración anterior, relativa a los carriles incluidos.
- `material` admite `"ADN"` o `"PCR"` para los encabezados LEV de 1 % y 1,5 %, respectivamente. Si no hay registro, usa `null` para el título genérico. Un `titulo` explícito puede indicar otra condición documentada.

La salida conserva el origen por SHA-256 y registra el espejo, el giro y el mapa de carriles. El ajuste tonal opcional solo afecta a las copias de presentación. Conserva el recorte original y los carriles separados para cualquier revisión posterior. La etapa de GelGenie se ejecuta por separado, cuando corresponde. Usa un directorio de trabajo externo para copias y pruebas.
