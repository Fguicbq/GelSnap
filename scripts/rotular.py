import argparse
from contextlib import contextmanager
import hashlib
import json
from math import ceil, cos, floor, isfinite, radians, sin
from pathlib import Path
import re
import sys
import unicodedata

from PIL import Image, ImageDraw, ImageFont, ImageOps

from ajuste_visual import preparar_ajuste

BACKGROUND = "#faf8f4"
TEXT = "#282019"
DETAIL = "#8c4e35"
MARCADORES = {"λ": "λ", "1 kb": "1 kb", "100 pb": "100 pb", "por confirmar": "Marcador por confirmar"}
TITULOS = {"ADN": "Gel de agarosa 1 %", "PCR": "Gel de agarosa 1,5 %"}
EXTENSIONES = {".png", ".jpg", ".jpeg", ".tif", ".tiff"}


def fuente(tamano):
    for nombre in ("C:/Windows/Fonts/arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(nombre, tamano)
        except OSError:
            continue
    return ImageFont.load_default(size=tamano)


@contextmanager
def abrir_imagen(ruta, espejo):
    if ruta.suffix.lower() not in EXTENSIONES:
        raise ValueError("Usa una captura JPG, PNG o TIFF.")
    with Image.open(ruta) as original:
        if getattr(original, "n_frames", 1) != 1:
            raise ValueError("Elige una sola página o fotograma del gel.")
        with ImageOps.exif_transpose(original).convert("RGB") as orientada:
            if espejo:
                with ImageOps.mirror(orientada) as reflejada:
                    yield reflejada
            else:
                yield orientada


def validar_destino(salida):
    if salida.exists() or salida.is_symlink():
        raise FileExistsError(f"Ya existe el destino: {salida}")
    if not salida.parent.is_dir():
        raise FileNotFoundError(f"No existe la carpeta superior: {salida.parent}")


def previsualizar(ruta, salida, espejo):
    validar_destino(salida)
    if salida.suffix.lower() != ".png":
        raise ValueError("La vista previa debe tener extensión .png.")
    with abrir_imagen(ruta, espejo) as imagen:
        ancho, alto = imagen.size
        imagen.thumbnail((1500, 1000), Image.Resampling.LANCZOS)
        margen_x, margen_y = 70, 54
        plano = Image.new("RGB", (imagen.width + margen_x + 18, imagen.height + margen_y + 18), BACKGROUND)
        plano.paste(imagen, (margen_x, margen_y))
        guia = ImageDraw.Draw(plano)
        font = fuente(15)
        modo = " · espejo horizontal" if espejo else ""
        guia.text((10, 10), f"{ancho} × {alto} px{modo} · coordenadas de la imagen orientada", font=font, fill=TEXT)
        for i in range(11):
            x = margen_x + round(i * (imagen.width - 1) / 10)
            y = margen_y + round(i * (imagen.height - 1) / 10)
            guia.line((x, margen_y - 6, x, margen_y - 1), fill=DETAIL)
            guia.line((margen_x - 6, y, margen_x - 1, y), fill=DETAIL)
            guia.text((x, margen_y - 9), str(round(i * ancho / 10)), fill=TEXT, font=font, anchor="mb")
            guia.text((margen_x - 9, y), str(round(i * alto / 10)), fill=TEXT, font=font, anchor="rm")
        plano.save(salida)


def numero(valor, campo):
    if type(valor) not in (int, float) or not isfinite(valor):
        raise ValueError(f"{campo} debe ser un número finito.")
    return valor


def recortar(imagen, config, angulo):
    centro_x, centro_y = (numero(x, "centro") for x in config["centro"])
    ancho, alto = config["tamano"]
    if any(type(x) is not int or x <= 0 for x in (ancho, alto)):
        raise ValueError("El ancho y el alto deben ser enteros positivos.")
    theta = radians(angulo)
    c, s = cos(theta), sin(theta)
    borde_x = abs(c) * ancho / 2 + abs(s) * alto / 2
    borde_y = abs(s) * ancho / 2 + abs(c) * alto / 2
    if min(centro_x-borde_x, centro_y-borde_y, imagen.width-centro_x-borde_x,
           imagen.height-centro_y-borde_y) < -1e-8:
        raise ValueError("El recorte inclinado sale de la imagen. Ajusta su centro o tamaño.")
    izquierda, arriba = centro_x-ancho/2, centro_y-alto/2
    if angulo == 0 and izquierda == floor(izquierda) and arriba == floor(arriba):
        return imagen.crop((int(izquierda), int(arriba), int(izquierda)+ancho, int(arriba)+alto))
    offset_x = centro_x - c * ancho / 2 + s * alto / 2
    offset_y = centro_y - s * ancho / 2 - c * alto / 2
    return imagen.transform((ancho, alto), Image.Transform.AFFINE,
                            (c, -s, offset_x, s, c, offset_y), Image.Resampling.BICUBIC)


def definir_carriles(filas, ancho, espejo):
    if not isinstance(filas, list) or not filas or not isinstance(filas[0], dict) or "marcador" not in filas[0]:
        raise ValueError("El primer carril visible debe declararse como marcador.")
    xs = [numero(f["x"], "x del carril") for f in filas]
    if not all(0 < x < ancho for x in xs) or any(a >= b for a, b in zip(xs, xs[1:])):
        raise ValueError("Indica los centros x dentro del recorte, de izquierda a derecha.")
    cortes = [0] + [round((a+b)/2) for a, b in zip(xs, xs[1:])] + [ancho]
    if any(a >= b for a, b in zip(cortes, cortes[1:])):
        raise ValueError("Dos centros son demasiado próximos para separar sus carriles.")
    pozos = [fila.get("pozo_original") for fila in filas]
    if any("pozo_original" in fila for fila in filas):
        if any(type(pozo) is not int or pozo < 1 for pozo in pozos):
            raise ValueError("Indica un pozo_original entero positivo en todos los carriles.")
        orden_original = pozos[::-1] if espejo else pozos
        if any(a >= b for a, b in zip(orden_original, orden_original[1:])):
            raise ValueError("Los números de pozo_original deben aumentar de izquierda a derecha en la captura sin espejo.")
    else:
        pozos = range(len(filas), 0, -1) if espejo else range(1, len(filas) + 1)
    mapa = []
    muestras = 0
    for i, (fila, pozo) in enumerate(zip(filas, pozos)):
        if "marcador" in fila:
            tipo = fila["marcador"]
            if tipo not in MARCADORES or "etiqueta" in fila:
                raise ValueError("Para un marcador usa λ, 1 kb, 100 pb o por confirmar, sin etiqueta adicional.")
            etiqueta = MARCADORES[tipo]
        else:
            muestras += 1
            etiqueta = fila.get("etiqueta", f"M{muestras}")
        if not isinstance(etiqueta, str) or not etiqueta.strip() or not etiqueta.isprintable():
            raise ValueError("Cada etiqueta debe contener texto visible en una sola línea.")
        mapa.append({"carril_visible": i+1, "carril_original": pozo,
                     "etiqueta": etiqueta, "rol": "marcador" if "marcador" in fila else "muestra",
                     "centro_x": xs[i], "limites_x": [cortes[i], cortes[i+1]]})
    return mapa


def dibujar_rotulos(recorte, carriles, titulo):
    escala = min(2.0, 1500 / recorte.width)
    ancho = max(1, round(recorte.width * escala))
    alto = max(1, round(recorte.height * escala))
    margen = 48
    arriba = 112
    panel = Image.new("RGB", (ancho + margen * 2, arriba + alto + 25), BACKGROUND)
    panel.paste(recorte.resize((ancho, alto), Image.Resampling.LANCZOS), (margen, arriba))
    pluma = ImageDraw.Draw(panel)
    pluma.text((margen, 15), titulo, font=fuente(29), fill=TEXT)
    # Alternar niveles deja más espacio si las etiquetas se tocan.
    ocupacion = [float("-inf"), float("-inf")]
    fuente_carril = fuente(20 if len(carriles) <= 16 else 17)
    for carril in carriles:
        x = margen + round(carril["centro_x"] * ancho / recorte.width)
        etiqueta = carril["etiqueta"]
        ancho_texto = pluma.textlength(etiqueta, font=fuente_carril)
        left = max(3, min(x - ancho_texto / 2, panel.width - ancho_texto - 3))
        nivel = next((n for n, fin in enumerate(ocupacion) if fin + 5 <= left), None)
        if nivel is None or ancho_texto > panel.width - 6:
            raise ValueError("Los rótulos son demasiado largos o están muy juntos. Acórtalos.")
        y = 74 if nivel == 0 else 48
        pluma.text((left, y), etiqueta, font=fuente_carril, fill=TEXT)
        pluma.line((x, 96, x, 105), fill=DETAIL, width=2)
        ocupacion[nivel] = left + ancho_texto
    return panel


def nombre_carril(carril):
    etiqueta = carril["etiqueta"].replace("λ", "lambda")
    ascii_text = unicodedata.normalize("NFKD", etiqueta).encode("ascii", "ignore").decode()
    seguro = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")[:42] or "carril"
    return f'{carril["carril_visible"]:02d}-{seguro}.png'


def guardar_comparacion(salida, recorte, panel, carriles, lut):
    with recorte.point(lut * 3) as editado:
        editado.save(salida / "recorte-editado.png")
        with dibujar_rotulos(editado, carriles, "Imagen editada") as inferior:
            comparacion = Image.new("RGB", (panel.width, panel.height + inferior.height + 22), BACKGROUND)
            comparacion.paste(panel, (0, 0))
            comparacion.paste(inferior, (0, panel.height + 22))
            comparacion.save(salida / "comparacion.png")


def rotular(archivo, salida):
    validar_destino(salida)
    config = json.loads(archivo.read_text(encoding="utf-8-sig"))
    ruta = (archivo.parent / config["imagen"]).resolve(strict=True)
    espejo = config.get("espejo", False)
    if type(espejo) is not bool:
        raise ValueError("espejo debe ser true o false.")
    angulo = numero(config.get("angulo", 0), "ángulo")
    if abs(angulo) > 45:
        raise ValueError("Ángulo fuera de rango para enderezado. Usa una captura con los pozos arriba.")
    material = config.get("material")
    if material not in (None, "ADN", "PCR"):
        raise ValueError("material debe ser ADN, PCR o null.")
    titulo = config.get("titulo", TITULOS.get(material, "Gel de agarosa"))
    if not isinstance(titulo, str) or not titulo.strip() or not titulo.isprintable():
        raise ValueError("El título debe contener texto visible en una sola línea.")
    with ruta.open("rb") as f:
        original_sha = hashlib.file_digest(f, "sha256").hexdigest()
    with abrir_imagen(ruta, espejo) as imagen:
        recorte = recortar(imagen, config["recorte"], angulo)
        carriles = definir_carriles(config["carriles"], recorte.width, espejo)
        panel = dibujar_rotulos(recorte, carriles, titulo)
        lut, ajuste = (preparar_ajuste(recorte, config["ajuste_visual"])
                       if "ajuste_visual" in config else (None, None))
        salida.mkdir()
        (salida / "carriles").mkdir()
        recorte.save(salida / "recorte.png")
        panel.save(salida / "gel-rotulado.png")
        if ajuste is not None:
            (salida / "ajuste-visual.json").write_text(json.dumps(ajuste, ensure_ascii=False, indent=2), encoding="utf-8")
            if lut is not None:
                guardar_comparacion(salida, recorte, panel, carriles, lut)
        for c in carriles:
            izq, der = c["limites_x"]
            c["archivo"] = "carriles/" + nombre_carril(c)
            with recorte.crop((izq, 0, der, recorte.height)) as corte:
                corte.save(salida / c["archivo"])
        datos = {"imagen_original": str(ruta), "sha256_original": original_sha,
                 "espejo_horizontal": espejo, "angulo_antihorario": angulo,
                 "recorte": config["recorte"], "titulo": titulo, "carriles": carriles}
        if ajuste is not None:
            datos["ajuste_visual"] = {"estado": ajuste["estado"], "registro": "ajuste-visual.json"}
        (salida / "trazabilidad.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{len(carriles)} carriles exportados en {salida}")


def main():
    cli = argparse.ArgumentParser(description="Previsualiza, recorta y rotula imágenes de geles de agarosa.")
    comandos = cli.add_subparsers(dest="comando", required=True)
    preview = comandos.add_parser("previsualizar", help="Genera una vista completa con reglas en píxeles.")
    preview.add_argument("imagen", type=Path)
    preview.add_argument("salida_png", type=Path)
    preview.add_argument("--espejo", action="store_true")
    render = comandos.add_parser("rotular", help="Genera el recorte, los rótulos y las tiras por carril.")
    render.add_argument("config", type=Path)
    render.add_argument("carpeta_salida", type=Path)
    args = cli.parse_args()
    try:
        if args.comando == "previsualizar":
            previsualizar(args.imagen, args.salida_png, args.espejo)
        else:
            rotular(args.config, args.carpeta_salida)
    except (OSError, ValueError, KeyError, TypeError) as error:
        cli.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
