#!/usr/bin/env python3
"""The terminal: colours and profiles of Konsole, light and dark.

    tools/konsole.py <output folder>

The background and the text are those of the views of colors/, so that the open tab and the terminal are one
surface. Konsole does not take the sixteen colours of the programs from the system: they are here, and they
do not follow the accent. Konsole changes from one profile to the other with the theme
(config/defaults-konsolerc).
"""

import configparser
import sys
from pathlib import Path

COLORS = Path(__file__).resolve().parent.parent / "colors"
Color = tuple[int, int, int]

# Black, red, green, yellow, blue, magenta, cyan and white: normal and intense.
PALETTES = {
    "Light": (
        ("1b1b1b", "c42b1c", "0f7b0f", "9d5d00", "005fb8", "8a3fb0", "00728a", "d6d6d6"),
        ("6e6e6e", "a4170b", "0a5f0a", "7a4700", "004a92", "6d2b90", "005a6e", "ffffff"),
    ),
    "Dark": (
        ("3b3b3b", "f1707b", "6ccb5f", "e0b83f", "60a8f5", "c58fe8", "4cc2d6", "d6d6d6"),
        ("9a9a9a", "ff99a4", "93e088", "f7d774", "8cc8ff", "ddb5f7", "85ddeb", "ffffff"),
    ),
}

# With fewer fields in Font, Qt reads the weight on its old scale, where 400 is bold.
PROFILE = """[Appearance]
ColorScheme=Merlon{variant}
Font=Droid Sans Mono,12,-1,5,400,0,0,0,0,0,0,0,0,0,0,1

[Cursor Options]
CursorShape=1

[General]
Name=Merlon {variant}
Parent=FALLBACK/
TerminalColumns=120
TerminalMargin=8
TerminalRows=30

[Terminal Features]
BlinkingCursorEnabled=true
"""


def view(variant: str) -> tuple[Color, Color]:
    """Background and text of the views in the colour scheme of the system."""
    scheme = configparser.ConfigParser(interpolation=None, strict=False)
    scheme.read(COLORS / f"Aerro{variant}.colors")
    section = scheme["Colors:View"]
    background, text = (tuple(int(part) for part in section[key].split(",")) for key in ("BackgroundNormal", "ForegroundNormal"))
    return background, text


def color_scheme(variant: str) -> str:
    background, text = view(variant)
    normal, intense = ([tuple(bytes.fromhex(color)) for color in row] for row in PALETTES[variant])
    # Faint text is a third of the way to the background.
    faint = lambda color: tuple(round((2 * c + b) / 3) for c, b in zip(color, background))  # noqa: E731
    entries = {"Background": background, "BackgroundFaint": background, "BackgroundIntense": background,
               "Foreground": text, "ForegroundFaint": faint(text), "ForegroundIntense": text}
    for index in range(8):
        entries |= {f"Color{index}": normal[index], f"Color{index}Faint": faint(normal[index]), f"Color{index}Intense": intense[index]}
    groups = [f"[{name}]\nColor={','.join(map(str, color))}\n" for name, color in entries.items()]
    return "\n".join([*groups, f"[General]\nDescription=Merlon {variant}\nOpacity=1\n"])


def write(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        (folder / f"Merlon{variant}.colorscheme").write_text(color_scheme(variant))
        (folder / f"Merlon{variant}.profile").write_text(PROFILE.format(variant=variant))


if __name__ == "__main__":
    write(Path(sys.argv[1]))
