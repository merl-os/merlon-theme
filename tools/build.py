#!/usr/bin/env python3
"""Assembles in a folder everything Aerro installs, with the paths of the system.

    tools/build.py <folder>

Used by scripts/dev.sh and by the package. It compiles nothing: it copies the Union style, generates the
Plasma one (plasma.py) and the colours of the terminal (konsole.py), and writes the global themes.
"""

import json
import shutil
import sys
from pathlib import Path

import konsole
import plasma

ROOT = Path(__file__).resolve().parent.parent

# The global theme puts together Aerro and what plasmacenter-desktop already does: icons, window
# decoration, wallpaper, splash screen and taskbar.
DEFAULTS = """[kdeglobals][KDE]
widgetStyle=Union
unionStyle=aerro

[kdeglobals][General]
ColorScheme=Aerro{Variant}

[kdeglobals][Icons]
Theme={icons}

[plasmarc][Theme]
name=aerro

[Wallpaper]
Image=PlasmaCenter

[kcminputrc][Mouse]
cursorTheme=Breeze_Light

[kwinrc][org.kde.kdecoration2]
library=org.plasmacenter.decoration
theme=PlasmaCenter

[ksplashrc][KSplash]
Theme=org.plasmacenter.{variant}
"""

LAYOUT = """// Desktop of a new account.

for (const desktop of desktopsForActivity(currentActivity())) {
    desktop.wallpaperPlugin = "org.kde.image";
}
loadTemplate("org.plasmacenter.taskbar");
"""


def global_theme(folder: Path, variant: str, name: str, name_es: str) -> None:
    contents = folder / "contents"
    (contents / "layouts").mkdir(parents=True)
    icons = "PlasmaCenter-dark" if variant == "dark" else "PlasmaCenter"
    (contents / "defaults").write_text(DEFAULTS.format(variant=variant, Variant=variant.capitalize(), icons=icons))
    (contents / "layouts" / "org.kde.plasma.desktop-layout.js").write_text(LAYOUT)
    previews = ROOT / "global" / "previews" / variant
    if previews.is_dir():
        shutil.copytree(previews, contents / "previews")
    metadata = {
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Name": "Merlon"}],
            "Description": "Centered taskbar, and windows and widgets with flat, rounded controls",
            "Description[es]": "Barra de tareas centrada, y ventanas y widgets con controles lisos y redondeados",
            "Id": f"org.aerro.{variant}",
            "License": "GPL-3.0-or-later",
            "Name": name,
            "Name[es]": name_es,
            "Version": plasma.VERSION,
        },
    }
    (folder / "metadata.json").write_text(json.dumps(metadata, indent=4, ensure_ascii=False) + "\n")


def build(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    share = out / "usr" / "share"
    shutil.copytree(ROOT / "union" / "aerro", share / "union" / "styles" / "aerro")
    shutil.copytree(ROOT / "colors", share / "color-schemes")
    plasma.write(share / "plasma" / "desktoptheme" / "aerro")
    konsole.write(share / "konsole")
    themes = share / "plasma" / "look-and-feel"
    global_theme(themes / "org.aerro.light", "light", "Merlon Light", "Merlon claro")
    global_theme(themes / "org.aerro.dark", "dark", "Merlon Dark", "Merlon oscuro")
    for source, target in (
        ("style-kdeglobals", share / "aerro" / "xdg" / "kdeglobals"),
        ("defaults-kdeglobals", share / "aerro" / "xdg-defaults" / "kdeglobals"),
        ("defaults-konsolerc", share / "aerro" / "xdg-defaults" / "konsolerc"),
        ("zz-aerro.sh", out / "etc" / "xdg" / "plasma-workspace" / "env" / "zz-aerro.sh"),
    ):
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "config" / source, target)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
