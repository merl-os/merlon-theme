#!/usr/bin/env python3
"""Lo que Union entiende de verdad al leer el estilo, preguntado con union-ruleinspector.

    tests/test_cascade.py [carpeta montada por tools/build.py]

Union toma la primera definición de cada variable, al revés que CSS, y cuando no entiende un
fichero vuelve a Brisa sin avisar en pantalla. Si KDE cambia cualquiera de las dos cosas, falla aquí.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(sys.argv.pop(1)) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else Path(__file__).resolve().parent.parent / "build/root"
TYPES = ("Button", "TextField", "MenuItem", "Menu", "TabButton", "ItemViewItem", "Slider", "ProgressBar", "ScrollBar")


def inspect(home: str, style: str, kind: str) -> str:
    env = {
        "PATH": "/usr/bin", "LANG": "C.UTF-8", "HOME": home, "QT_QPA_PLATFORM": "offscreen", "DBUS_SESSION_BUS_ADDRESS": "disabled:",
        "UNION_STYLE_NAME": style, "UNION_DISABLE_STYLE_CACHE": "1", "QT_FORCE_STDERR_LOGGING": "1",
    }  # fmt: skip
    done = subprocess.run(["union-ruleinspector", "--type", kind], env=env, capture_output=True, text=True, timeout=30)
    return done.stdout + done.stderr


@unittest.skipUnless(shutil.which("union-ruleinspector"), "necesita plasma-union")
class Cascade(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.home = tempfile.TemporaryDirectory()
        styles = Path(cls.home.name) / ".local/share/union/styles"
        styles.mkdir(parents=True)
        os.symlink(ROOT.resolve() / "usr/share/union/styles/aerro", styles / "aerro")
        with ThreadPoolExecutor(4) as pool:
            ask = lambda style: dict(zip(TYPES, pool.map(lambda kind: inspect(cls.home.name, style, kind), TYPES)))  # noqa: E731
            cls.aerro, cls.breeze = ask("aerro"), ask("breeze")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.home.cleanup()

    def test_no_errors(self) -> None:
        for kind, text in self.aerro.items():
            errors = [line for line in text.splitlines() if "union.css" in line]
            self.assertFalse(errors, f"{kind}: {errors[:3]}")

    def test_our_rules_arrive(self) -> None:
        for kind in TYPES:
            self.assertTrue(self.aerro[kind].strip(), f"{kind}: sin respuesta")
            self.assertFalse(self.aerro[kind] == self.breeze[kind], f"{kind}: es igual que en Brisa")

    def test_first_variable_wins(self) -> None:
        """tokens.css cambia variables de Brisa: --corner-radius es 5 allí y 4 aquí."""
        self.assertIn("radius: 4", self.aerro["Button"])
        self.assertNotIn("radius: 5", self.aerro["Button"])


if __name__ == "__main__":
    unittest.main()
