#!/usr/bin/env python3
"""Pruebas de los ficheros que se instalan. No necesitan pantalla ni sesión.

    tests/test_files.py [carpeta montada por tools/build.py]
"""

import gzip
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(sys.argv.pop(1)) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else Path(__file__).resolve().parent.parent / "build/root"
SHARE = ROOT / "usr/share"
THEME = SHARE / "plasma/desktoptheme/aerro"
BREEZE = Path("/usr/share/plasma/desktoptheme/default")
CSS = SHARE / "union/styles/aerro/contents"
PIECES = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")


def ids(path: Path) -> list[str]:
    data = gzip.decompress(path.read_bytes()) if path.suffix == ".svgz" else path.read_bytes()
    return [node.get("id") for node in ET.fromstring(data).iter() if node.get("id")]


# Piezas de Brisa que faltan a propósito: `(fichero, expresión, motivo)`.
SKIPPED = [
    (r".*", r"^(sb|sl|sr|st|msc|pc|[a-e]|shadow-corner|shadow-side|shadow-\w+-\d)$", "piezas de las que Brisa saca otras"),
    (r".*", r"shadow-hint-\w+-inset$", "plasmashell y los widgets solo leen shadow-hint-*-margin"),
    (r".*", r"hint-compose-over-border$", "solo hace falta con bordes que no llevan el relleno debajo"),
    (r"widgets/tasks", r"^(north|west|east)-", "Plasma usa la pieza sin lado"),
    (r"widgets/button", r"^shadow-", "los botones no tienen sombra"),
    (r"widgets/background", r"^toolbutton-pressed-", "resto de otro fichero"),
    (r"widgets/frame", r"^border-", "nadie la usa: Frame y GroupBox piden plain, raised y sunken"),
    (r"widgets/pager", r"^(Checkerboard|pattern\d+)$", "dibujo interno"),
    (r"widgets/scrollbar", r"^private-hint-show-separator$", "sin línea entre la barra y el contenido"),
    (r"widgets/(slider|switch)", r"^shadow$", "se usan las que llevan el nombre de la pieza"),
]


class PlasmaStyle(unittest.TestCase):
    def test_frames_are_whole(self) -> None:
        """Un marco sin una de sus nueve piezas se dibuja roto."""
        for path in THEME.rglob("*.svg"):
            found = ids(path)
            self.assertEqual(len(found), len(set(found)), f"{path.name}: nombres repetidos")
            prefixes = {name[: -len("topleft")] for name in found if name.endswith("topleft")}
            for prefix in prefixes:
                missing = [p for p in PIECES if prefix + p not in found]
                self.assertFalse(missing, f"{path.name}: a «{prefix}» le falta {missing}")

    @unittest.skipUnless(BREEZE.is_dir(), "necesita el estilo de Plasma de serie")
    def test_nothing_of_breeze_is_missing(self) -> None:
        """Plasma no busca en Brisa pieza a pieza: lo que falte en un fichero nuestro no se dibuja."""
        noise = re.compile(r"^(svg|path|rect|g|layer|defs|namedview|metadata|style|circle|ellipse|linearGradient|radialGradient|stop|use|filter|fe|clipPath|mask|base$|grid|guide|perspective|current-color|hint-|text|tspan|image|polygon|line)[\w.:-]*$|\d{3,}")
        problems = []
        for path in sorted(THEME.rglob("*.svg")):
            name = path.relative_to(THEME).with_suffix("").as_posix()
            original = next((p for p in (BREEZE / f"{name}.svgz", BREEZE / f"{name}.svg") if p.exists()), None)
            if not original:
                continue
            ours = set(ids(path))
            skipped = [re.compile(rule) for file, rule, _ in SKIPPED if re.fullmatch(file, name)]
            missing = [i for i in ids(original) if i not in ours and not noise.match(i) and not any(r.search(i) for r in skipped)]
            groups = sorted({re.sub(r"(top|bottom)?(left|right)$|(top|bottom|center)$", "*", i) for i in missing})
            if groups:
                problems.append(f"{name}: {', '.join(groups)}")
        self.assertFalse(problems, "piezas de Brisa que faltan:\n" + "\n".join(problems))

    def test_colors_come_from_the_scheme(self) -> None:
        """Un color fijo no seguiría ni al modo oscuro ni al color de acento. La sombra sí es negra."""
        for path in THEME.rglob("*.svg"):
            for node in ET.parse(path).iter():
                fill = node.get("fill", "none")
                fixed = fill not in ("none", "currentColor") and not fill.startswith("url(")
                self.assertFalse(fixed and node.get("fill-opacity") != "0", f"{path.name}: color fijo {fill}")


class UnionStyle(unittest.TestCase):
    def sheets(self) -> dict[str, str]:
        return {p.name: re.sub(r"/\*.*?\*/", "", p.read_text(), flags=re.S) for p in (CSS / "css").glob("*.css")}

    def test_box_values(self) -> None:
        """Con dos valores, Union los lee al revés que CSS (horizontal, vertical): siempre cuatro, o uno."""
        for name, text in self.sheets().items():
            for prop, value in re.findall(r"^\s*(padding|margin|inset):\s*([^;]+);", text, flags=re.M):
                self.assertIn(len(re.sub(r"\([^)]*\)", "", value).split()), (1, 4), f"{name}: {prop}: {value}")

    def test_variables_exist(self) -> None:
        sheets = self.sheets()
        breeze = "".join(p.read_text() for p in Path("/usr/share/union/styles/breeze/contents/css").glob("*.css"))
        defined = set(re.findall(r"(--[\w-]+)\s*:", "".join(sheets.values()) + breeze))
        for name, text in sheets.items():
            unknown = set(re.findall(r"var\((--[\w-]+)", text)) - defined
            self.assertFalse(unknown if breeze else {v for v in unknown if v.startswith("--aerro")}, f"{name}: sin definir")

    def test_unused_tokens(self) -> None:
        text = "".join(self.sheets().values())
        for token in set(re.findall(r"^\s*(--aerro-[\w-]+)\s*:", text, flags=re.M)):
            self.assertIn(f"var({token})", text, f"{token} no se usa")

    def test_files_exist(self) -> None:
        for name, text in self.sheets().items():
            for target in re.findall(r'@import "([^"/]+)"|url\("?([^")]+)"?\)', text):
                target = target[0] or target[1]
                self.assertTrue((CSS / "css" / target).exists() or (CSS / "images" / target).exists() or (CSS / target).exists(), f"{name}: falta {target}")


class Packages(unittest.TestCase):
    def test_selection_keeps_its_color(self) -> None:
        """Union pinta lo elegido con el acento también en las ventanas sin foco. Si el esquema cambia
        ahí el color del texto, el Monitor del sistema escribe en oscuro sobre el acento."""
        schemes = sorted((SHARE / "color-schemes").glob("*.colors"))
        self.assertEqual([path.stem for path in schemes], ["AerroDark", "AerroLight"])
        for path in schemes:
            section = path.read_text().split("[ColorEffects:Inactive]")[1].split("[")[0]
            self.assertIn("ChangeSelectionColor=false", section, path.name)
            self.assertIn(f"ColorScheme={path.stem}\n", path.read_text())

    def test_metadata(self) -> None:
        for path in ROOT.rglob("metadata.json"):
            data = json.loads(path.read_text())
            self.assertEqual(data.get("KPlugin", data).get("Id", path.parent.name), path.parent.name, path)

    def test_global_themes_name_what_exists(self) -> None:
        """Un nombre que no existe no da error: Plasma pone otra cosa y no avisa."""
        both = lambda rel: (SHARE / rel).exists() or (Path("/usr/share") / rel).exists()  # noqa: E731
        for variant in ("light", "dark"):
            text = (SHARE / f"plasma/look-and-feel/org.aerro.{variant}/contents/defaults").read_text()
            value = lambda key: re.search(rf"^{key}=(.+)$", text, flags=re.M)[1]  # noqa: E731, B023
            self.assertTrue(both(f"union/styles/{value('unionStyle')}"))
            self.assertTrue(both(f"plasma/desktoptheme/{value('name')}"))
            self.assertTrue(both(f"color-schemes/{value('ColorScheme')}.colors"))
            if Path("/usr/share/plasma/look-and-feel/org.plasmacenter.light").exists():
                self.assertTrue(both(f"icons/{re.search(r'Icons.\nTheme=(.+)', text)[1]}"))
                self.assertTrue(both(f"wallpapers/{value('Image')}"))
                self.assertTrue(both(f"plasma/look-and-feel/org.plasmacenter.{variant}/contents/splash"))


if __name__ == "__main__":
    unittest.main()
