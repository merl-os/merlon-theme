# Aerro

Tema de Plasma 6.8 con el aspecto de Windows 11. Hermano de `../merlon-control-panel` y `../merlon-taskmanager`.

## Órdenes

- `scripts/dev.sh test` — monta `build/root` y pasa las pruebas (1 s). No toca la sesión.
- `scripts/gallery.sh <carpeta>` — dibuja los controles sin abrir ventanas.
- `scripts/desktop.sh <carpeta>` — sesión desechable de Plasma y capturas (~25 s).
  `DESKTOP_PARTS=shell|apps|more` hace una parte; `DESKTOP_APPS="/ruta/programa"` añade programas.
- `scripts/dev.sh rpm` y `scripts/rpmtest.sh <carpeta>` — paquetes y su comprobación.
- `scripts/kinoite.sh` — las pruebas y las dependencias en la imagen de Kinoite; es lo que pasa la CI.

`dev.sh build`, `test` e `install` vuelven a montar `build/root`: no los lances mientras haya una
sesión de `sandbox.sh` abierta, porque la usa y pasaría a verse con Brisa.

No abras más de cuatro sesiones de `sandbox.sh` a la vez, contando las de los proyectos hermanos. Con
más se han caído en el mismo segundo `plasmashell`, `kwin_wayland`, `plasmacenter` y la galería de
QML, con y sin Aerro. En la galería el fallo fue en `libnvidia-eglcore.so`; en los demás se supone,
porque `plasmashell` cayó en el mismo hilo de dibujo. Ante una caída, repite primero esa parte sola.

## Reglas

- Los cambios de aspecto se prueban en `sandbox.sh`, nunca en la sesión del usuario. `apply`,
  `unapply` e `install` solo si lo pide.
- Código, comentarios del CSS y textos de origen, en inglés; guiones, pruebas y documentación, en español.
- Nada de Microsoft: ni dibujos, ni fuentes, ni marcas.
- Sin colores fijos: todo sale del esquema de KDE para que siga el modo oscuro y el acento.

## Union (el CSS)

No es CSS de navegador. Lo comprobado con la 6.8.4:

- El estilo se elige con `widgetStyle=Union` y `unionStyle=aerro`, los dos en `[KDE]` de kdeglobals.
  `plasma-apply-lookandfeel` no conoce `unionStyle`: lo ponen `config/zz-aerro.sh` o `dev.sh apply`.
- En las variables gana la **primera** definición; en las reglas, la última. Por eso `tokens.css` se
  importa antes y después de Brisa.
- `padding`, `margin` e `inset` con dos valores son «horizontal, vertical», al revés que en CSS.
  Se escriben siempre con cuatro.
- No hay gradientes, `calc()`, transiciones ni `background-image: none` (para eso está `blank.svg`).
- Las imágenes se dibujan a 1x y se estiran: a escala 1,7 un círculo sale octogonal. Los puntos y
  tiradores se hacen con bordes. `SANDBOX_SCALE=1.7 SANDBOX_SIZE=3840x2160` lo enseña.
- Si no entiende un fichero vuelve a Brisa sin avisar en pantalla. El error sale por stderr, con
  `union.css`; `gallery.sh` y `desktop.sh` lo buscan.
- El selector de descendiente no llega a través de pestañas, pilas o zonas desplazables. Una
  excepción como «salvo en los diálogos» falla dentro de ellas: se enumera dónde **sí** se aplica
  algo, para que lo que se escape quede como un control normal (`buttons.css`, `lists.css`).
- En un `QDialog`, `:highlighted` vale para todos los botones.
- Lo elegido lleva el acento también en ventanas sin foco. Por eso los esquemas de `colors/` son los de
  PlasmaCenter con `ChangeSelectionColor=false`: si aquellos cambian, hay que volver a copiarlos.
- Un `inset` con un lado a 0 hace desaparecer los separadores de menú en QtWidgets.
- `UNION_STYLE_NAME=aerro union-ruleinspector --type Button` enseña lo que resuelve. Su `--style`
  no carga el estilo. `UNION_DISABLE_STYLE_CACHE=1` al probar.

## Estilo de Plasma (`tools/plasma.py`)

- Hereda de Brisa por ficheros enteros. Si un SVG existe, lo que le falte no se dibuja:
  `test_nothing_of_breeze_is_missing` lo compara con el de serie.
- No puede heredar del de `plasmacenter`, así que sus superficies están copiadas aquí.
- `widgets/background` lleva las piezas `blurred` y `blurred-mask`: con ellas, Plasma desenfoca el
  fondo de pantalla detrás de los widgets.
