#!/usr/bin/env python3
"""What Union really understands when it reads the style, asked with union-ruleinspector.

    tests/test_cascade.py [folder assembled by tools/build.py]

Union takes the first definition of each variable, unlike CSS, and when it does not understand a file
it goes back to Breeze without showing anything. If KDE changes either of these, this fails.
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
            self.assertTrue(self.aerro[kind].strip(), f"{kind}: no answer")
            self.assertFalse(self.aerro[kind] == self.breeze[kind], f"{kind}: same as in Breeze")

    def test_first_variable_wins(self) -> None:
        """tokens.css changes Breeze variables: --corner-radius is 5 there and 4 here."""
        self.assertIn("radius: 4", self.aerro["Button"])
        self.assertNotIn("radius: 5", self.aerro["Button"])


if __name__ == "__main__":
    unittest.main()
