# GelSnap

GelSnap convierte una captura de electroforesis en un recorte rotulado y una imagen por carril. Puedes usarlo como skill, ejecutarlo directamente con Python o abrirlo desde el navegador. La captura original se conserva intacta.

## Inicio rápido

| Dónde trabajas | Cómo empezar |
| --- | --- |
| Asistente de IA en el navegador | Pega el mensaje de abajo con el enlace al repositorio. |
| Asistente de terminal con soporte para Agent Skills | Instala `gelsnap` con el comando `npx skills`. |
| Terminal con Python | Clona el repositorio y ejecuta el ejemplo local. |
| Navegador, sin editar código | Abre [GelSnap en Colab](https://colab.research.google.com/github/Fguicbq/GelSnap/blob/main/GelSnap.ipynb), ejecuta la celda y pulsa **Cargar mi gel**. |

### Consultar a una IA con el enlace

Adjunta un gel o pide usar el ejemplo público de IMG_5280. Pega este mensaje.

```text
Usa GelSnap desde https://github.com/Fguicbq/GelSnap.
Lee README.md y SKILL.md. Usa la captura adjunta o el ejemplo IMG_5280 si no adjunté una.
Quiero un recorte rotulado con el marcador primero y una imagen por carril.
Responde brevemente, con un máximo de tres pasos.
Si puedes ejecutar GelSnap, usa el script del repositorio y entrega los archivos generados.
Si no puedes ejecutarlo, recomienda primero GelSnap en Colab, sin editar código:
https://colab.research.google.com/github/Fguicbq/GelSnap/blob/main/GelSnap.ipynb
Indica que ejecute la celda y pulse «Cargar mi gel». Si ya tiene un JSON de GelSnap,
puede cargarlo junto con la imagen. Si solo tiene la foto, puede marcar el recorte
y los pozos en pantalla. Para el ejemplo, basta con elegir «Probar con IMG_5280».
Avisa en una frase si no pudiste generar los resultados.
```

Si el asistente no puede ejecutar GelSnap, puedes abrir el [cuaderno de Colab](https://colab.research.google.com/github/Fguicbq/GelSnap/blob/main/GelSnap.ipynb) y cargar tu foto directamente. Los asistentes que abren un clon local pueden empezar por [AGENTS.md](AGENTS.md).

### Instalar como skill

El [instalador `npx skills`](https://github.com/vercel-labs/skills#install-a-skill) requiere Node.js 22.20 o posterior. Comprueba tu versión con `node --version` y ejecuta el comando desde el proyecto donde quieres usar la skill. El instalador permite elegir entre los agentes compatibles que detecte. La instalación normal es por proyecto. Añade `-g` para instalarla para tu usuario.

```sh
npx skills add Fguicbq/GelSnap --skill gelsnap --copy
```

Pide usar **gelsnap** en tu asistente. En Codex puedes invocarla con `$gelsnap`. La compatibilidad depende de que el agente cargue el formato Agent Skills y pueda ejecutar Python. [Estándar Agent Skills](https://agentskills.io/specification) · [CLI de instalación](https://github.com/vercel-labs/skills)

### Ejecutar en cualquier terminal con Python

Requiere Git y Python 3.11 o posterior. Si en tu equipo el intérprete se llama `python3` o usas `py -3` en Windows, usa ese comando en lugar de `python`.

```sh
git clone https://github.com/Fguicbq/GelSnap.git
cd GelSnap
python -m pip install -r requirements.txt
python scripts/rotular.py rotular examples/img-5280/configuracion-ajuste.json salida-img-5280
```

Abre `salida-img-5280/comparacion.png` para ver el recorte original y el editado alineados. Para una captura propia, genera una vista con regla mediante `previsualizar` y prepara el JSON siguiendo [SKILL.md](SKILL.md#uso-del-script).

### Usar Colab sin editar código

1. [Abre GelSnap en Colab](https://colab.research.google.com/github/Fguicbq/GelSnap/blob/main/GelSnap.ipynb), pulsa **▶** en la celda y elige **Cargar mi gel**. Para probarlo con una captura pública, elige **Probar con IMG_5280**.
2. Si ya tienes el JSON de GelSnap, selecciona **la captura y su JSON juntos**. El cuaderno reutiliza el recorte y los carriles y genera el ZIP directamente.
3. Si cargas solo la imagen, refleja la vista si el marcador está a la derecha, arrastra un recorte y marca los centros de los pozos. Para una hilera regular, marca los dos extremos, indica el total de pozos y pulsa **Repartir entre dos extremos**. Revisa las marcas y pulsa **Generar resultados**.

El ZIP incluye la figura rotulada, el recorte limpio, una tira por carril y un JSON reutilizable. Puedes volver a cargar ese JSON junto con la misma captura. Colab recibe los archivos en su entorno remoto. Para procesarlos en tu equipo, usa la [terminal local](#ejecutar-en-cualquier-terminal-con-python). [Cómo carga cuadernos Google Colab](https://research.google.com/colaboratory/faq.html)

## Ejemplos del laboratorio

Ambas capturas son de geles de PCR y se presentan con el encabezado «Gel de agarosa 1,5 %» según la convención LEV. Los rótulos M1–M11 numeran las posiciones visibles después del reflejo. Los pozos con señal tenue o sin banda visible conservan su número.

### IMG_5280 · Marcador de 1 kb

**Captura original**

<a href="examples/img-5280/original.jpg"><img src="examples/img-5280/original.jpg" width="820" alt="IMG_5280 original con marcador de 1 kb a la derecha"></a>

**Figura rotulada**

<a href="examples/img-5280/gel-rotulado.png"><img src="examples/img-5280/gel-rotulado.png" width="820" alt="IMG_5280 recortado con marcador de 1 kb a la izquierda y carriles M1 a M11"></a>

[Vista orientada con regla](examples/img-5280/vista-orientada.png) · [Recorte limpio](examples/img-5280/recorte.png) · [Configuración](examples/img-5280/configuracion.json) · [Carril del marcador](examples/img-5280/carriles/01-1-kb.png) · [Carril M1](examples/img-5280/carriles/02-m1.png)

### IMG_5023 · Marcador de 100 pb

**Captura original**

<a href="examples/img-5023/original.jpg"><img src="examples/img-5023/original.jpg" width="820" alt="IMG_5023 original con marcador de 100 pb a la derecha"></a>

**Figura rotulada**

<a href="examples/img-5023/gel-rotulado.png"><img src="examples/img-5023/gel-rotulado.png" width="820" alt="IMG_5023 recortado con marcador de 100 pb a la izquierda y carriles M1 a M11"></a>

[Vista orientada con regla](examples/img-5023/vista-orientada.png) · [Recorte limpio](examples/img-5023/recorte.png) · [Configuración](examples/img-5023/configuracion.json) · [Carril del marcador](examples/img-5023/carriles/01-100-pb.png) · [Carril M1](examples/img-5023/carriles/02-m1.png)

**Máscara de GelGenie**

Los contornos verdes marcan solo la banda más intensa de cada carril de muestra con una banda definida (M1–M6). El marcador de 100 pb se conserva completo, con las referencias usadas en dorado.

<a href="examples/img-5023/comparacion-gelgenie.png"><img src="examples/img-5023/comparacion-gelgenie.png" width="820" alt="IMG_5023 con la máscara de GelGenie sobre la banda más intensa de M1 a M6 y el marcador a la izquierda"></a>

[Tabla de cuantificación de las bandas principales (CSV)](examples/img-5023/cuantificacion-principales.csv) · [Método y calibración de IMG_5023](examples/img-5023/gelgenie.md)

## Cómo funciona

1. **Orientar.** La vista previa muestra la captura completa con reglas en píxeles. Si el marcador está a la derecha, el espejo horizontal lo lleva a la izquierda y revierte el orden de los carriles.
2. **Recortar y enderezar.** La configuración indica el centro, las dimensiones y el ángulo. El recorte conserva los pozos y la zona de migración visible. En las dos capturas de ejemplo se aplicó un enderezado leve.
3. **Rotular.** Se indica el centro de cada pozo en el recorte. El marcador conserva su tipo y los carriles de muestra se numeran M1, M2, M3… o usan los identificadores declarados.
4. **Separar los carriles.** El script corta entre los centros de pozos adyacentes y guarda una tira PNG por carril. La trazabilidad guarda la huella SHA-256 del original, los parámetros geométricos y el mapa de carriles. Si el recorte excluye pozos y conoces la posición física de cada carril, indica `pozo_original` en cada uno para conservar esos números en `carril_original`.

## Reproducir un ejemplo

Requiere Python 3.11 o posterior y Pillow 10.1 o posterior. Ejecuta desde la raíz del repositorio.

```powershell
python -m pip install -r requirements.txt
python scripts/rotular.py previsualizar examples/img-5280/original.jpg img-5280-vista.png --espejo
python scripts/rotular.py rotular examples/img-5280/configuracion.json salida-img-5280
python scripts/rotular.py rotular examples/img-5023/configuracion.json salida-img-5023
```

Usa nombres de salida nuevos en cada ejecución. Cada carpeta generada contiene `recorte.png`, `gel-rotulado.png`, `carriles/` con los 12 carriles y `trazabilidad.json`. El repositorio incluye dos tiras representativas por ejemplo. Para preparar otra captura, consulta [SKILL.md](SKILL.md).

## Ajustar brillo y contraste de forma opcional

En **IMG_4896**, el recorte original aparece arriba y el editado abajo, a la misma escala. Con **gamma 0,65** y **factor de contraste 0,95** se distinguen mejor las bandas tenues del marcador de 100 pb y el doblete de M4.

<a href="examples/img-4896/comparacion.png"><img src="examples/img-4896/comparacion.png" width="820" alt="IMG_4896 antes y después del ajuste, con el marcador de 100 pb a la izquierda y los carriles alineados"></a>

Para aplicar estos mismos valores a otra captura, añade al JSON de su recorte el campo `"ajuste_visual": {"modo": "manual", "gamma": 0.65, "contraste": 0.95}`. También puedes probar el flujo con la [configuración publicada de IMG_5280](examples/img-5280/configuracion-ajuste.json).

```powershell
python scripts/rotular.py rotular examples/img-5280/configuracion-ajuste.json salida-img-5280-ajustada
```

La salida incluye `comparacion.png` y los parámetros aplicados en `ajuste-visual.json`. Para decidir si conviene una curva en otra captura, el [modo automático](references/ajuste-visual.md) compara una banda tenue señalada con su fondo vecino y prueba primero los cambios más pequeños.

## Cuantificar bandas con GelGenie de forma opcional

Si necesitas comparar intensidades o estimar concentración, consulta las [buenas prácticas de captura y calibración](references/cuantificacion-gelgenie.md). El flujo abre GelGenie por separado, conserva el marcador y selecciona una banda principal por carril. Las bandas secundarias se incluyen solo cuando se solicitan. La máscara se puede obtener de la copia editada y la intensidad se mide sobre el recorte original.

## Referencia y créditos

Adaptamos a las necesidades del laboratorio el flujo de visualización y revisión de máscaras de **GelGenie para QuPath**. Sus capturas sirvieron como referencia para presentar las bandas y sus contornos. La segmentación y la cuantificación opcionales usan los modelos y el método de GelGenie. [Capturas de GelGenie en QuPath](https://github.com/mattaq31/GelGenie/tree/main/qupath-gelgenie/screenshots) · [Repositorio GelGenie](https://github.com/mattaq31/GelGenie) · [Artículo de GelGenie en Nature Communications](https://doi.org/10.1038/s41467-025-59189-0)
