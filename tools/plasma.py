#!/usr/bin/env python3
"""El estilo de Plasma: paneles, barra de tareas, widgets y los controles de dentro.

    tools/plasma.py <carpeta de salida>

Cada superficie es un marco de KSvg: nueve piezas de nombre fijo, que se estiran. Los colores son
clases del esquema del usuario (ColorScheme-*), así que el mismo dibujo vale para claro y oscuro y
sigue el color de acento. Lo que no está aquí lo pone Brisa, fichero a fichero: si un SVG existe,
tiene que llevar todas las piezas que se usen de él.

La base (marcos, sombras y barra de tareas) viene de distro/tools/theme.py de PlasmaCenter.
"""

import json
import sys
from pathlib import Path

VERSION = "0.1.0"
SHADOW = 20  # lo que sobresale la sombra de menús, paneles emergentes y widgets
CSS = """<style id="current-color-scheme" type="text/css">
.ColorScheme-Text { color:#1b1b1b; }
.ColorScheme-Background { color:#f3f3f3; }
.ColorScheme-Highlight { color:#0067c0; }
.ColorScheme-HighlightedText { color:#ffffff; }
.ColorScheme-ViewBackground { color:#ffffff; }
.ColorScheme-ButtonBackground { color:#fbfbfb; }
.ColorScheme-NeutralText { color:#9d5d00; }
.ColorScheme-PositiveText { color:#0f7b0f; }
</style>"""


def paint(cls: str, opacity: float, path: str) -> str:
    return f'<path class="ColorScheme-{cls}" fill="currentColor" fill-opacity="{opacity:g}" d="{path}"/>' if opacity else ""


def disc(cls: str, opacity: float, center: float, radius: float) -> str:
    return f'<circle class="ColorScheme-{cls}" fill="currentColor" fill-opacity="{opacity:g}" cx="{center:g}" cy="{center:g}" r="{radius:g}"/>'


def circle_line(cls: str, opacity: float, center: float, radius: float, width: float = 1) -> str:
    return (
        f'<circle class="ColorScheme-{cls}" fill="none" stroke="currentColor" stroke-opacity="{opacity:g}" stroke-width="{width:g}" '
        f'cx="{center:g}" cy="{center:g}" r="{radius:g}"/>'
    )


def corner_flips(n: float) -> dict[str, str]:
    """Las cuatro esquinas son la de arriba a la izquierda, volteada."""
    return {
        "topleft": "translate(0 0)",
        "topright": f"translate({n} 0) scale(-1 1)",
        "bottomleft": f"translate(0 {n}) scale(1 -1)",
        "bottomright": f"translate({n} {n}) scale(-1 -1)",
    }


class Sheet:
    """Un SVG con todas las piezas de un fichero, una debajo de otra."""

    def __init__(self) -> None:
        self.items: list[str] = [CSS]
        self.y = 0.0

    def place(self, ident: str, width: float, height: float, body: str = "") -> None:
        """Una pieza dibujada desde (0, 0); el rectángulo transparente fija su tamaño."""
        self.items.append(
            f'<g id="{ident}" transform="translate(0 {self.y:g})">'
            f'<rect width="{width:g}" height="{height:g}" fill="#000" fill-opacity="0"/>{body}</g>'
        )
        self.y += int(height) + 4

    def hint(self, ident: str, width: float = 1, height: float = 1) -> None:
        self.items.append(f'<rect id="{ident}" x="200" y="{self.y:g}" width="{width:g}" height="{height:g}" fill="none"/>')
        self.y += int(height) + 4

    def margins(self, prefix: str, top: float, right: float, bottom: float, left: float, kind: str = "margin") -> None:
        for side, value in (("top", top), ("bottom", bottom)):
            self.hint(f"{prefix}hint-{side}-{kind}", 10, value)
        for side, value in (("left", left), ("right", right)):
            self.hint(f"{prefix}hint-{side}-{kind}", value, 10)

    def frame(self, prefix: str, layers: list[tuple], corner: int = 8, center: int = 16, bottom: str = "") -> None:
        """Relleno de esquinas redondas. Cada capa: (clase, opacidad, radio, margen hacia dentro)."""
        n, m = corner, center
        for name, flip in corner_flips(n).items():
            body = "".join(paint(c, o, f"M{i} {i + r}A{r} {r} 0 0 1 {i + r} {i}H{n}V{n}H{i}Z") for c, o, r, i in layers)
            self.place(f"{prefix}{name}", n, n, f'<g transform="{flip}">{body}</g>')
        self.place(f"{prefix}top", m, n, "".join(paint(c, o, f"M0 {i}H{m}V{n}H0Z") for c, o, _, i in layers))
        self.place(f"{prefix}bottom", m, n, "".join(paint(c, o, f"M0 0H{m}V{n - i}H0Z") for c, o, _, i in layers) + bottom)
        self.place(f"{prefix}left", n, m, "".join(paint(c, o, f"M{i} 0H{n}V{m}H{i}Z") for c, o, _, i in layers))
        self.place(f"{prefix}right", n, m, "".join(paint(c, o, f"M0 0H{n - i}V{m}H0Z") for c, o, _, i in layers))
        self.place(f"{prefix}center", m, m, "".join(paint(c, o, f"M0 0H{m}V{m}H0Z") for c, o, _, _ in layers))

    def bordered(self, prefix: str, fills: list[tuple], radius: int, line: float, cls: str = "Text", width: float = 1,
                 under: tuple | None = None) -> None:  # fmt: skip
        """Fondo (capas de clase y opacidad) con una línea alrededor.

        `under` es una línea más marcada en el borde de abajo: (clase, opacidad, grosor).
        """
        n, m, r, w = 8, 16, radius, width
        q = max(r - w, 0)
        ring = f"M0 {r}A{r} {r} 0 0 1 {r} 0H{n}V{w}H{r}A{q} {q} 0 0 0 {w} {r}V{n}H0Z" if r else f"M0 0H{n}V{w}H{w}V{n}H0Z"
        area = f"M0 {r}A{r} {r} 0 0 1 {r} 0H{n}V{n}H0Z" if r else f"M0 0H{n}V{n}H0Z"
        fill = lambda path: "".join(paint(c, o, path) for c, o in fills)  # noqa: E731
        # La parte de la esquina que queda por debajo de la altura de la línea.
        low = ""
        if under:
            c, o, t = under
            x = r - (r * r - (r - t) ** 2) ** 0.5 if r else 0
            low = paint(c, o, f"M{x:.3f} {t}A{r} {r} 0 0 1 {r} 0H{n}V{t}Z" if r else f"M0 0H{n}V{t}H0Z")
        for name, flip in corner_flips(n).items():
            extra = low if name.startswith("bottom") else ""
            self.place(f"{prefix}{name}", n, n, f'<g transform="{flip}">{fill(area)}{paint(cls, line, ring)}{extra}</g>')
        flat = paint(under[0], under[1], f"M0 {n - under[2]}H{m}V{n}H0Z") if under else ""
        self.place(f"{prefix}top", m, n, fill(f"M0 0H{m}V{n}H0Z") + paint(cls, line, f"M0 0H{m}V{w}H0Z"))
        self.place(f"{prefix}bottom", m, n, fill(f"M0 0H{m}V{n}H0Z") + paint(cls, line, f"M0 {n - w}H{m}V{n}H0Z") + flat)
        self.place(f"{prefix}left", n, m, fill(f"M0 0H{n}V{m}H0Z") + paint(cls, line, f"M0 0H{w}V{m}H0Z"))
        self.place(f"{prefix}right", n, m, fill(f"M0 0H{n}V{m}H0Z") + paint(cls, line, f"M{n - w} 0H{n}V{m}H{n - w}Z"))
        self.place(f"{prefix}center", m, m, fill(f"M0 0H{m}V{m}H0Z"))

    def shadow(self, radius: int, strength: float, size: int = SHADOW, prefix: str = "shadow-", kind: str = "margin") -> None:
        """Sombra que se difumina hacia fuera; por debajo de la superficie no hay nada, que puede ser translúcida."""
        n, m = size + radius, 16
        fade = lambda t: strength * (1 - t) ** 2.4  # noqa: E731
        steps = [i / 10 for i in range(11)]
        linear = "".join(f'<stop offset="{1 - t:.2f}" stop-color="#000" stop-opacity="{fade(t):.4f}"/>' for t in reversed(steps))
        inner = radius / n
        radial = f'<stop offset="0" stop-color="#000" stop-opacity="{strength}"/>' + "".join(
            f'<stop offset="{inner + (1 - inner) * t:.4f}" stop-color="#000" stop-opacity="{fade(t):.4f}"/>' for t in steps
        )
        self.items.append(
            f'<defs><linearGradient id="fade-in" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{size}">{linear}</linearGradient>'
            f'<linearGradient id="fade-side" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{size}" y2="0">{linear}</linearGradient>'
            f'<radialGradient id="fade-corner" gradientUnits="userSpaceOnUse" cx="{n}" cy="{n}" r="{n}">{radial}</radialGradient></defs>'
        )
        cut = f"A{radius} {radius} 0 0 0 {size} {n}" if radius else ""
        corner = f'<path d="M0 0H{n}V{size}{cut}V{n}H0Z" fill="url(#fade-corner)"/>'
        for name, flip in corner_flips(n).items():
            self.place(f"{prefix}{name}", n, n, f'<g transform="{flip}">{corner}</g>')
        across = f'<rect width="{m}" height="{size}" fill="url(#fade-in)"/>'
        down = f'<rect width="{size}" height="{m}" fill="url(#fade-side)"/>'
        self.place(f"{prefix}top", m, n, across)
        self.place(f"{prefix}bottom", m, n, f'<g transform="translate(0 {n}) scale(1 -1)">{across}</g>')
        self.place(f"{prefix}left", n, m, down)
        self.place(f"{prefix}right", n, m, f'<g transform="translate({n} 0) scale(-1 1)">{down}</g>')
        self.place(f"{prefix}center", m, m)
        self.margins(prefix, size, size, size, size, kind)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        size = int(self.y) + 10
        body = "\n".join(self.items)
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="260" height="{size}" viewBox="0 0 260 {size}">\n{body}\n</svg>\n')


# --- Superficies --------------------------------------------------------------------------


def surface(radius: int, opacity: float, margin: int, line: float = 0.12) -> Sheet:
    """Paneles emergentes y avisos."""
    sheet = Sheet()
    sheet.bordered("", [("Background", opacity)], radius, line)
    sheet.margins("", margin, margin, margin, margin)
    sheet.frame("mask-", [("Text", 1, radius, 0)])
    sheet.shadow(radius, 0.22)
    return sheet


def panel(opacity: float) -> Sheet:
    """La barra de tareas. Con 48 px de alto quedan 40 para los botones."""
    sheet = Sheet()
    sheet.bordered("", [("Background", opacity)], 0, 0.10)
    sheet.margins("", 4, 4, 4, 4)
    sheet.margins("thick-", 4, 4, 4, 4)
    sheet.hint("thick-center", 10, 10)
    sheet.frame("mask-", [("Text", 1, 0, 0)])
    sheet.shadow(0, 0.10, 8)
    return sheet


def widget_background(opacity: float, blurred: bool) -> Sheet:
    """Tarjeta de un widget del escritorio. Las piezas `blurred` son las del acrílico: Plasma
    desenfoca el fondo de pantalla con la forma de `blurred-mask` y pone encima `blurred`."""
    sheet = Sheet()
    sheet.bordered("", [("Background", opacity)], 8, 0.12)
    sheet.margins("", 12, 12, 12, 12)
    if blurred:
        sheet.bordered("blurred-", [("Background", 0.72)], 8, 0.12)
        sheet.margins("blurred-", 12, 12, 12, 12)
        sheet.frame("blurred-mask-", [("Text", 1, 8, 0)])
    sheet.frame("mask-", [("Text", 1, 8, 0)])
    sheet.shadow(8, 0.20)
    return sheet


def headings() -> Sheet:
    """Cabecera y pie de los paneles emergentes: sin fondo la primera, algo más oscuro el segundo."""
    sheet = Sheet()
    sheet.hint("hint-stretch-borders")
    sheet.frame("header-", [("Text", 0, 0, 0)])
    # Llega a los bordes de la ventana: solo son redondas las esquinas de abajo.
    for name, flip in corner_flips(8).items():
        path = "M0 7A7 7 0 0 1 7 0H8V8H0Z" if name.startswith("bottom") else "M0 0H8V8H0Z"
        sheet.place(f"footer-{name}", 8, 8, f'<g transform="{flip}">{paint("Text", 0.04, path)}</g>')
    for name, width, height in (("top", 16, 8), ("bottom", 16, 8), ("left", 8, 16), ("right", 8, 16), ("center", 16, 16)):
        sheet.place(f"footer-{name}", width, height, paint("Text", 0.04, f"M0 0H{width}V{height}H0Z"))
    sheet.margins("", 7, 7, 7, 7)
    return sheet


def frames() -> Sheet:
    sheet = Sheet()
    sheet.bordered("plain-", [("Text", 0.025)], 4, 0.10)
    sheet.bordered("raised-", [("ButtonBackground", 1)], 4, 0.12)
    sheet.bordered("sunken-", [("Text", 0.04)], 4, 0.10)
    for kind in ("plain-", "raised-", "sunken-"):
        sheet.margins(kind, 6, 6, 6, 6)
    return sheet


def toolbar() -> Sheet:
    sheet = Sheet()
    sheet.frame("", [("Text", 0, 0, 0)])
    sheet.margins("", 4, 4, 4, 4)
    return sheet


def lines() -> Sheet:
    sheet = Sheet()
    sheet.place("horizontal-line", 16, 1, paint("Text", 0.10, "M0 0H16V1H0Z"))
    sheet.place("vertical-line", 1, 16, paint("Text", 0.10, "M0 0H1V16H0Z"))
    return sheet


# --- Barra de tareas ----------------------------------------------------------------------


def tasks() -> Sheet:
    """Botones de la barra: recuadro con 4 px libres arriba y abajo y, dentro, la rayita de «abierto»."""
    sheet = Sheet()
    sheet.hint("hint-stretch-borders", 4, 4)
    corner, center, gap = 12, 24, 4  # 12 + 24 + 12: con un botón de 48 px no se estira nada
    plain = [("Text", 0, 4, gap)]
    # Blanco sobre claro y gris claro sobre oscuro: el fondo de las listas vale para los dos.
    over = [("Text", 0.05, 5, gap - 0.5), ("ViewBackground", 0.55, 4, gap)]
    active = [("Text", 0.07, 5, gap - 0.5), ("ViewBackground", 0.8, 4, gap)]

    def pill(width: float, cls: str, opacity: float) -> str:
        x, y = (center - width) / 2, corner - gap - 3
        return f'<rect class="ColorScheme-{cls}" fill="currentColor" fill-opacity="{opacity}" x="{x:g}" y="{y}" width="{width}" height="3" rx="1.5"/>'

    states = {
        "normal": (plain, pill(6, "Text", 0.45)), "minimized": (plain, pill(6, "Text", 0.45)),
        "focus": (active, pill(16, "Highlight", 1)), "hover": (over, ""),
        "normal-hover": (over, pill(6, "Text", 0.45)), "minimized-hover": (over, pill(6, "Text", 0.45)),
        "focus-hover": (active, pill(16, "Highlight", 1)),
        "attention": ([("NeutralText", 0.25, 4, gap)], pill(16, "NeutralText", 1)),
        "attention-hover": ([("NeutralText", 0.35, 4, gap)], pill(16, "NeutralText", 1)),
    }  # fmt: skip
    # Los lanzadores piden primero la pieza de su lado. «hover» a secas la usan los botones de
    # PlasmaCenter (Inicio, ajustes rápidos), que ya miden 40 px: llega hasta el borde.
    for side in ("south", "north", "west", "east", "launcher"):
        states[f"{side}-hover"] = states["hover"]
    states["hover"] = ([(cls, opacity, radius, inset - gap + 0.5) for cls, opacity, radius, inset in over], "")
    for name, (layers, bottom) in states.items():
        sheet.frame(f"{name}-", layers, corner=corner, center=center, bottom=bottom)
        # Plasma solo usa sus tamaños de icono (22, 32, 48…): con estos márgenes sale a 32 en barras de
        # 48 a 55 px. Un poco arriba, porque la rayita también pesa.
        # Los lados son la separación entre iconos: 4 px, que se suman al alto de la barra.
        sheet.margins(f"{name}-", 3, 2, 5, 2)
    # Tan ancho como lo que lleve hecho, así que las esquinas tienen que caber en muy poco.
    line = '<rect class="ColorScheme-PositiveText" fill="currentColor" width="16" height="3"/>'
    sheet.frame("progress-", [("PositiveText", 0.12, 2, 0)], corner=3, bottom=line)
    for side in ("top", "bottom", "left", "right"):
        sheet.place(f"group-expander-{side}", 6, 6)
    return sheet


def pager() -> Sheet:
    """Escritorios virtuales: el actual, con el acento."""
    sheet = Sheet()
    sheet.bordered("normal-", [("Text", 0.05)], 3, 0.18)
    sheet.bordered("hover-", [("Text", 0.10)], 3, 0.30)
    sheet.bordered("active-", [("Highlight", 0.22)], 3, 1, cls="Highlight")
    return sheet


# --- Listas, pestañas y menús -------------------------------------------------------------


def tabs() -> Sheet:
    """Pestaña elegida y, con el mismo dibujo, el botón del panel que tiene algo abierto."""
    sheet = Sheet()
    sheet.hint("hint-stretch-borders", 4, 4)
    n, m, r, gap = 8, 16, 4, 4  # el recuadro deja `gap` arriba y abajo, donde el panel tiene su margen
    show = lambda path: paint("Text", 0.08, path)  # noqa: E731
    for side in ("north-", "south-", "west-", "east-", ""):
        x, y = (0, gap) if side not in ("west-", "east-") else (gap, 0)
        corner = show(f"M{x} {y + r}A{r} {r} 0 0 1 {x + r} {y}H{n}V{n}H{x}Z")
        prefix = f"{side}active-tab-"
        for name, flip in corner_flips(n).items():
            sheet.place(prefix + name, n, n, f'<g transform="{flip}">{corner}</g>')
        sheet.place(f"{prefix}top", m, n, show(f"M0 {y}H{m}V{n}H0Z"))
        sheet.place(f"{prefix}bottom", m, n, show(f"M0 0H{m}V{n - y}H0Z"))
        sheet.place(f"{prefix}left", n, m, show(f"M{x} 0H{n}V{m}H{x}Z"))
        sheet.place(f"{prefix}right", n, m, show(f"M0 0H{n - x}V{m}H0Z"))
        sheet.place(f"{prefix}center", m, m, show(f"M0 0H{m}V{m}H0Z"))
        sheet.margins(prefix, 6, 6, 6, 6)
    return sheet


def rows(states: dict[str, float], top: float, side: float) -> Sheet:
    """Filas de listas y menús: recuadro redondeado, más oscuro cuanto más elegida."""
    sheet = Sheet()
    sheet.hint("hint-tile-center")
    for name, opacity in states.items():
        sheet.frame(f"{name}-", [("Text", opacity, 4, 0)])
        sheet.margins(f"{name}-", top, side, top, side)
    return sheet


def list_items() -> Sheet:
    sheet = rows({"normal": 0, "hover": 0.06, "pressed": 0.09, "section": 0}, 6, 6)
    sheet.place("separator", 16, 1, paint("Text", 0.10, "M0 0H16V1H0Z"))
    return sheet


# --- Controles ----------------------------------------------------------------------------


def button() -> Sheet:
    """`hover`, `focus` y `pressed` se dibujan encima de `normal`; los de `toolbutton`, solos."""
    sheet = Sheet()
    sheet.hint("hint-stretch-borders")
    sheet.bordered("normal-", [("ButtonBackground", 1)], 4, 0.12, under=("Text", 0.10, 1))
    sheet.frame("hover-", [("Text", 0.04, 4, 0)])
    sheet.frame("pressed-", [("Text", 0.09, 4, 0)])
    sheet.frame("toolbutton-hover-", [("Text", 0.06, 4, 0)])
    sheet.frame("toolbutton-pressed-", [("Text", 0.09, 4, 0)])
    sheet.bordered("focus-", [], 4, 0.9, width=2)
    sheet.bordered("toolbutton-focus-", [], 4, 0.9, width=2)
    for name in ("normal", "hover", "pressed", "focus", "toolbutton-hover", "toolbutton-pressed", "toolbutton-focus"):
        sheet.margins(f"{name}-", 6, 8, 6, 8)
    return sheet


def round_button() -> Sheet:
    """Botones redondos. Hay un dibujo por tamaño para que las líneas caigan en su píxel."""
    sheet = Sheet()
    for prefix, size in (("", 32), ("16-16-", 16), ("22-22-", 22), ("24-24-", 24)):
        c = size / 2
        sheet.place(f"{prefix}normal", size, size, disc("ButtonBackground", 1, c, c - 0.5) + circle_line("Text", 0.14, c, c - 0.5))
        sheet.place(f"{prefix}hover", size, size, disc("Text", 0.06, c, c))
        sheet.place(f"{prefix}pressed", size, size, disc("Text", 0.10, c, c))
        sheet.place(f"{prefix}focus", size, size, circle_line("Text", 0.9, c, c - 1, 2))
    sheet.place("shadow", 32, 32)
    return sheet


def field() -> Sheet:
    """Campo de texto: el borde de abajo destaca, y con el foco es del color de acento."""
    sheet = Sheet()
    sheet.hint("hint-tile-center", 2, 2)
    sheet.hint("hint-focus-over-base", 2, 2)
    sheet.bordered("base-", [("ViewBackground", 1)], 4, 0.12, under=("Text", 0.45, 1))
    sheet.margins("base-", 6, 8, 6, 8)
    sheet.frame("hover-", [("Text", 0.03, 4, 0)])
    sheet.bordered("focus-", [], 4, 0, under=("Highlight", 1, 2))
    sheet.bordered("focusframe-", [], 4, 0, under=("Highlight", 1, 2))
    for name in ("hover", "focus", "focusframe"):
        sheet.margins(f"{name}-", 0.001, 0.001, 0.001, 0.001)
    return sheet


def switch() -> Sheet:
    """Interruptor de 40 x 20. El tirador mide lo que la barra para que quede margen a los lados."""
    sheet = Sheet()
    sheet.hint("hint-stretch-borders", 4, 4)
    sheet.hint("hint-bar-size", 40, 20)
    end = "M10 0A10 10 0 0 0 10 20Z"
    ring = "M10 0A10 10 0 0 0 10 20V19A9 9 0 0 1 10 1Z"
    flip = "translate(10 0) scale(-1 1)"
    off, off_line = 0.04, 0.5
    sheet.place("inactive-left", 10, 20, paint("Text", off, end) + paint("Text", off_line, ring))
    sheet.place("inactive-right", 10, 20, f'<g transform="{flip}">{paint("Text", off, end)}{paint("Text", off_line, ring)}</g>')
    sheet.place("inactive-center", 16, 20, paint("Text", off, "M0 0H16V20H0Z") + paint("Text", off_line, "M0 0H16V1H0ZM0 19H16V20H0Z"))
    sheet.place("active-left", 10, 20, paint("Highlight", 1, end))
    sheet.place("active-right", 10, 20, f'<g transform="{flip}">{paint("Highlight", 1, end)}</g>')
    sheet.place("active-center", 16, 20, paint("Highlight", 1, "M0 0H16V20H0Z"))
    sheet.place("handle", 20, 20, disc("Text", 0.65, 10, 6))
    sheet.place("handle-active", 20, 20, disc("HighlightedText", 1, 10, 6))
    # Plasma usa los dos de abajo tanto encendido como apagado: con borde se ven sobre ambos.
    for name, radius in (("handle-hover", 7), ("handle-pressed", 7.5)):
        sheet.place(name, 20, 20, disc("ViewBackground", 1, 10, radius) + circle_line("Text", 0.45, 10, radius - 0.5))
    sheet.place("handle-focus", 24, 24, circle_line("Text", 0.9, 12, 10, 2))
    sheet.place("handle-shadow", 20, 20)
    return sheet


def slider() -> Sheet:
    """Carril fino, lleno de acento hasta el tirador: un disco con un punto dentro que crece."""
    sheet = Sheet()
    sheet.hint("hint-stretch-borders")
    sheet.hint("hint-handle-size", 20, 20)
    sheet.frame("groove-", [("Text", 0.4, 2, 0)], corner=2, center=8)
    sheet.frame("groove-highlight-", [("Highlight", 1, 2, 0)], corner=2, center=8)
    for way in ("horizontal", "vertical"):
        base = disc("ButtonBackground", 1, 10, 9.5) + circle_line("Text", 0.16, 10, 9.5)
        sheet.place(f"{way}-slider-handle", 20, 20, base + disc("Highlight", 1, 10, 5.5))
        sheet.place(f"{way}-slider-hover", 20, 20, disc("Highlight", 1, 10, 7))
        sheet.place(f"{way}-slider-focus", 26, 26, circle_line("Text", 0.9, 13, 12, 2))
        sheet.place(f"{way}-slider-shadow", 20, 20)
    return sheet


def radio() -> Sheet:
    sheet = Sheet()
    sheet.hint("hint-size", 18, 18)
    sheet.place("normal", 18, 18, disc("Text", 0.04, 9, 8.5) + circle_line("Text", 0.5, 9, 8.5))
    sheet.place("checked", 18, 18, disc("Highlight", 1, 9, 9))
    sheet.place("symbol", 8, 8, disc("HighlightedText", 1, 4, 4))
    sheet.place("hover", 18, 18, disc("Text", 0.06, 9, 9))
    sheet.place("focus", 24, 24, circle_line("Text", 0.9, 12, 11, 2))
    sheet.place("shadow", 18, 18)
    return sheet


def checkmarks() -> Sheet:
    """La marca trae su propio fondo de acento, porque debajo Plasma dibuja un botón corriente."""
    sheet = Sheet()
    mark = '<path class="ColorScheme-HighlightedText" d="M4 8.3 6.8 11 12 5.4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    sheet.place("checkbox", 16, 16, paint("Highlight", 1, "M0 4A4 4 0 0 1 4 0H12A4 4 0 0 1 16 4V12A4 4 0 0 1 12 16H4A4 4 0 0 1 0 12Z") + mark)
    sheet.place("radiobutton", 16, 16, disc("Highlight", 1, 8, 8) + disc("HighlightedText", 1, 8, 3.5))
    return sheet


def scrollbar() -> Sheet:
    sheet = Sheet()
    sheet.hint("hint-tile-center", 2, 2)
    sheet.hint("hint-scrollbar-size", 6, 6)
    for way in ("horizontal", "vertical"):
        sheet.frame(f"background-{way}-", [("Text", 0, 0, 0)], corner=3, center=4)
        sheet.margins(f"background-{way}-", 4, 4, 4, 4, "inset")
    for name, opacity in (("slider", 0.35), ("mouseover-slider", 0.55)):
        sheet.frame(f"{name}-", [("Text", opacity, 3, 0)], corner=3, center=4)
        sheet.margins(f"{name}-", 4, 4, 4, 4, "inset")
    return sheet


def progress() -> Sheet:
    sheet = Sheet()
    sheet.hint("hint-tile-center", 4, 4)
    sheet.hint("hint-bar-size", 4, 4)
    sheet.frame("bar-inactive-", [("Text", 0.14, 2, 0)], corner=2, center=4)
    sheet.frame("bar-active-", [("Highlight", 1, 2, 0)], corner=2, center=4)
    return sheet


# --- Todo junto ---------------------------------------------------------------------------


def write(out: Path) -> None:
    for folder, opacity in (("", 0.94), ("translucent/", 0.80), ("solid/", 1), ("opaque/", 1)):
        surface(8, opacity, 6).save(out / f"{folder}dialogs/background.svg")
        surface(4, max(opacity, 0.94), 6).save(out / f"{folder}widgets/tooltip.svg")
        panel(opacity).save(out / f"{folder}widgets/panel-background.svg")
    sheets = {
        "background": widget_background(0.92, blurred=True),
        "translucentbackground": widget_background(0.60, blurred=False),
        "actionbutton": round_button(),
        "bar_meter_horizontal": progress(),
        "button": button(),
        "checkmarks": checkmarks(),
        "frame": frames(),
        "line": lines(),
        "lineedit": field(),
        "listitem": list_items(),
        "menubaritem": rows({"normal": 0, "hover": 0.06, "pressed": 0.09}, 4, 8),
        "pager": pager(),
        "plasmoidheading": headings(),
        "radiobutton": radio(),
        "scrollbar": scrollbar(),
        "slider": slider(),
        "switch": switch(),
        "tabbar": tabs(),
        "tasks": tasks(),
        "toolbar": toolbar(),
        "viewitem": rows({"normal": 0, "hover": 0.06, "selected": 0.09, "selected+hover": 0.11}, 4, 6),
    }
    for name, sheet in sheets.items():
        sheet.save(out / f"widgets/{name}.svg")
    metadata = {
        "KPlugin": {
            "Authors": [{"Name": "Aerro"}],
            "Description": "Flat surfaces, rounded corners and accent-coloured controls",
            "Description[es]": "Superficies lisas, esquinas redondeadas y controles con el color de acento",
            "EnabledByDefault": True,
            "Id": "aerro",
            "License": "GPL-3.0-or-later",
            "Name": "Aerro",
            "Version": VERSION,
        },
        "X-Plasma-API": "5.0",
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=4, ensure_ascii=False) + "\n")
    (out / "plasmarc").write_text(
        "[AdaptiveTransparency]\nenabled=true\n\n[BlurBehindEffect]\nenabled=true\n\n"
        "[ContrastEffect]\nenabled=true\ncontrast=0.6\nintensity=1.1\nsaturation=1.8\n"
    )


if __name__ == "__main__":
    write(Path(sys.argv[1]))
