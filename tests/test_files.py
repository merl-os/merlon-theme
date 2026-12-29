#!/usr/bin/env python3
"""Tests of the files that get installed. They need no screen or session.

    tests/test_files.py [folder assembled by tools/build.py]
"""

import configparser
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
DOLPHIN = Path("/usr/bin/dolphin")
CSS = SHARE / "union/styles/aerro/contents"
PIECES = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")


def ids(path: Path) -> list[str]:
    data = gzip.decompress(path.read_bytes()) if path.suffix == ".svgz" else path.read_bytes()
    return [node.get("id") for node in ET.fromstring(data).iter() if node.get("id")]


# Breeze pieces that are missing on purpose: `(file, expression, reason)`.
SKIPPED = [
    (r".*", r"^(sb|sl|sr|st|msc|pc|[a-e]|shadow-corner|shadow-side|shadow-\w+-\d)$", "pieces Breeze makes others from"),
    (r".*", r"shadow-hint-\w+-inset$", "plasmashell and the widgets only read shadow-hint-*-margin"),
    (r".*", r"hint-compose-over-border$", "only needed with borders that do not have the fill below"),
    (r"widgets/tasks", r"^(north|west|east)-", "Plasma uses the piece without a side"),
    (r"widgets/button", r"^shadow-", "buttons have no shadow"),
    (r"widgets/background", r"^toolbutton-pressed-", "a leftover from another file"),
    (r"widgets/frame", r"^border-", "nobody uses it: Frame and GroupBox ask for plain, raised and sunken"),
    (r"widgets/pager", r"^(Checkerboard|pattern\d+)$", "dibujo interno"),
    (r"widgets/scrollbar", r"^private-hint-show-separator$", "no line between the bar and the content"),
    (r"widgets/(slider|switch)", r"^shadow$", "those with the name of the piece are used"),
]


class PlasmaStyle(unittest.TestCase):
    def test_frames_are_whole(self) -> None:
        """A frame without one of its nine pieces is drawn broken."""
        for path in THEME.rglob("*.svg"):
            found = ids(path)
            self.assertEqual(len(found), len(set(found)), f"{path.name}: nombres repetidos")
            prefixes = {name[: -len("topleft")] for name in found if name.endswith("topleft")}
            for prefix in prefixes:
                missing = [p for p in PIECES if prefix + p not in found]
                self.assertFalse(missing, f"{path.name}: “{prefix}” is missing {missing}")

    @unittest.skipUnless(BREEZE.is_dir(), "needs the default Plasma style")
    def test_nothing_of_breeze_is_missing(self) -> None:
        """Plasma does not look in Breeze piece by piece: what is missing from a file of ours is not drawn."""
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
        self.assertFalse(problems, "missing Breeze pieces:\n" + "\n".join(problems))

    def test_colors_come_from_the_scheme(self) -> None:
        """A fixed colour would follow neither dark mode nor the accent colour. The shadow is black."""
        for path in THEME.rglob("*.svg"):
            for node in ET.parse(path).iter():
                fill = node.get("fill", "none")
                fixed = fill not in ("none", "currentColor") and not fill.startswith("url(")
                self.assertFalse(fixed and node.get("fill-opacity") != "0", f"{path.name}: color fijo {fill}")


class UnionStyle(unittest.TestCase):
    def sheets(self) -> dict[str, str]:
        return {p.name: re.sub(r"/\*.*?\*/", "", p.read_text(), flags=re.S) for p in (CSS / "css").glob("*.css")}

    def test_box_values(self) -> None:
        """With two values, Union reads them the other way round from CSS (horizontal, vertical): always four, or one."""
        for name, text in self.sheets().items():
            for prop, value in re.findall(r"^\s*(padding|margin|inset):\s*([^;]+);", text, flags=re.M):
                self.assertIn(len(re.sub(r"\([^)]*\)", "", value).split()), (1, 4), f"{name}: {prop}: {value}")

    def test_variables_exist(self) -> None:
        sheets = self.sheets()
        breeze = "".join(p.read_text() for p in Path("/usr/share/union/styles/breeze/contents/css").glob("*.css"))
        defined = set(re.findall(r"(--[\w-]+)\s*:", "".join(sheets.values()) + breeze))
        for name, text in sheets.items():
            unknown = set(re.findall(r"var\((--[\w-]+)", text)) - defined
            self.assertFalse(unknown if breeze else {v for v in unknown if v.startswith("--aerro")}, f"{name}: not defined")

    def test_unused_tokens(self) -> None:
        text = "".join(self.sheets().values())
        for token in set(re.findall(r"^\s*(--aerro-[\w-]+)\s*:", text, flags=re.M)):
            self.assertIn(f"var({token})", text, f"{token} is not used")

    def test_files_exist(self) -> None:
        for name, text in self.sheets().items():
            for target in re.findall(r'@import "([^"/]+)"|url\("?([^")]+)"?\)', text):
                target = target[0] or target[1]
                self.assertTrue((CSS / "css" / target).exists() or (CSS / "images" / target).exists() or (CSS / target).exists(), f"{name}: {target} is missing")


def interface_of_dolphin() -> ET.Element:
    """The dolphinui.rc that the installed Dolphin has inside. Qt compresses it with zstd."""
    from compression import zstd

    program = DOLPHIN.read_bytes()
    found = []
    for match in re.finditer(re.escape(bytes.fromhex("28b52ffd")), program):
        try:
            data = zstd.ZstdDecompressor().decompress(program[match.start():])
        except zstd.ZstdError:
            continue
        if b'<gui name="dolphin"' in data:
            found.append(ET.fromstring(data))
    # The other one, with a lower version, is that of phones.
    return max(found, key=lambda gui: int(gui.get("version")))


class Dolphin(unittest.TestCase):
    @unittest.skipUnless(DOLPHIN.exists(), "needs Dolphin")
    def test_interface_is_up_to_date(self) -> None:
        """Dolphin says nothing if it leaves our toolbars out for being older than its own, or if a menu is missing."""
        ours, theirs = ET.parse(SHARE / "kxmlgui5/dolphin/dolphinui.rc").getroot(), interface_of_dolphin()
        # KDE looks for the version by itself, without an XML parser, and gives up if there is a comment before it.
        before = (SHARE / "kxmlgui5/dolphin/dolphinui.rc").read_text().split("<gui ")[0]
        self.assertNotIn("<!--", before)
        self.assertEqual(ours.get("version"), theirs.get("version"), "copy the dolphinui.rc of Dolphin again, with our toolbars")
        menus = lambda gui: [ET.canonicalize(ET.tostring(node), strip_text=True) for tag in ("MenuBar", "State") for node in gui.iter(tag)]  # noqa: E731
        self.assertEqual(menus(ours), menus(theirs))

    def test_main_toolbar_has_what_dolphin_needs(self) -> None:
        """Without the menu button, Dolphin adds it and leaves a copy of the interface in the user's folder. Without
        the address, it puts it over the files."""
        bars = {bar.get("name"): [a.get("name") for a in bar.iter("Action")] for bar in ET.parse(SHARE / "kxmlgui5/dolphin/dolphinui.rc").iter("ToolBar")}
        self.assertLessEqual({"hamburger_menu", "url_navigators"}, set(bars["mainToolBar"]))


class Terminal(unittest.TestCase):
    def read(self, path: Path) -> configparser.ConfigParser:
        config = configparser.ConfigParser(interpolation=None, strict=False)
        config.optionxform = str
        self.assertTrue(config.read(path), f"{path} is missing")
        return config

    def test_names_what_exists(self) -> None:
        """With a name that does not exist, Konsole goes back to its own profile and says nothing."""
        chosen = self.read(SHARE / "aerro/xdg-defaults/konsolerc")["LightDarkTheme"]
        for variant in ("Light", "Dark"):
            profile = self.read(SHARE / f"konsole/Merlon{variant}.profile")
            self.assertEqual(profile["General"]["Name"], chosen[f"{variant}ThemeProfile"])
            family, _, _, _, weight, *rest = profile["Appearance"]["Font"].split(",")
            self.assertEqual((family, weight, len(rest)), ("Droid Sans Mono", "400", 11), "with fewer fields, 400 is bold")
            self.assertTrue((SHARE / f"konsole/{profile['Appearance']['ColorScheme']}.colorscheme").exists())

    def test_colors_can_be_read(self) -> None:
        """The background is that of the open tab, and what programs write in colour is readable on it. Black and
        white are left out: programs also use them as backgrounds."""

        def light(color: str) -> float:
            parts = [int(part) / 255 for part in color.split(",")]
            linear = [part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        for variant in ("Light", "Dark"):
            scheme = self.read(SHARE / f"konsole/Merlon{variant}.colorscheme")
            background = scheme["Background"]["Color"]
            self.assertEqual(background, self.read(SHARE / f"color-schemes/Aerro{variant}.colors")["Colors:View"]["BackgroundNormal"])
            for name in ["Foreground", "Color0Intense", *(f"Color{i}{kind}" for i in range(1, 7) for kind in ("", "Intense"))]:
                low, high = sorted((light(background), light(scheme[name]["Color"])))
                self.assertGreaterEqual((high + 0.05) / (low + 0.05), 4.5, f"{variant}: {name}")


class Packages(unittest.TestCase):
    def test_selection_keeps_its_color(self) -> None:
        """Union paints the selection with the accent in unfocused windows too. If the scheme changes the
        colour of the text there, System Monitor writes in dark over the accent."""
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
        """A name that does not exist gives no error: Plasma puts something else and says nothing."""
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
