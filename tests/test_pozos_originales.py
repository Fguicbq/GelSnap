import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "rotular.py"


class PozosOriginalesTest(unittest.TestCase):
    def ejecutar(self, root, pozos, espejo):
        config = {
            "imagen": "original.png",
            "espejo": espejo,
            "recorte": {"centro": [160, 50], "tamano": [320, 100]},
            "carriles": [{"x": 50, "marcador": "1 kb"}, {"x": 150}, {"x": 250}],
        }
        for carril, pozo in zip(config["carriles"], pozos):
            carril["pozo_original"] = pozo
        ruta = root / "config.json"
        ruta.write_text(json.dumps(config), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), "rotular", str(ruta), str(root / "salida")],
            capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )

    def test_conserva_pozos_y_compatibilidad_con_configuraciones_anteriores(self):
        casos = [
            (False, [5, 6, 8], [5, 6, 8]),
            (True, [8, 6, 5], [8, 6, 5]),
            (False, [], [1, 2, 3]),
            (True, [], [3, 2, 1]),
        ]
        for espejo, pozos, esperados in casos:
            with self.subTest(espejo=espejo, pozos=pozos), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                Image.new("RGB", (320, 100)).save(root / "original.png")
                resultado = self.ejecutar(root, pozos, espejo)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                traza = json.loads((root / "salida" / "trazabilidad.json").read_text(encoding="utf-8"))
                self.assertEqual([c["carril_original"] for c in traza["carriles"]], esperados)
                self.assertEqual([c["carril_visible"] for c in traza["carriles"]], [1, 2, 3])

    def test_rechaza_pozos_incompletos_duplicados_o_fuera_de_orden(self):
        for pozos in ([5, 6], [5, 5, 7], [7, 6, 5], [0, 2, 3], [True, 2, 3]):
            with self.subTest(pozos=pozos), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                Image.new("RGB", (320, 100)).save(root / "original.png")
                resultado = self.ejecutar(root, pozos, espejo=False)
                self.assertEqual(resultado.returncode, 2, resultado.stderr)
                self.assertIn("pozo_original", resultado.stderr)
                self.assertFalse((root / "salida").exists())
