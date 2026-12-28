# Merlon Theme

A theme for Plasma 6.8 with the look of Windows 11. A sibling of `../merlon-control-panel` and `../merlon-taskmanager`.

The user sees it as **Merlon**; `aerro` stays in ids, files and packages, so that nothing already installed breaks. “Merlon Breeze”
is the other look, that of `plasmacenter-desktop`.

## Commands

- `scripts/dev.sh test` — assembles `build/root` and runs the tests (1 s). Does not touch the session.
- `scripts/gallery.sh <folder>` — draws the controls without opening windows.
- `scripts/desktop.sh <folder>` — a throwaway Plasma session and its screenshots (~25 s).
  `DESKTOP_PARTS=shell|apps|more` does one part; `DESKTOP_APPS="/path/to/program"` adds programs.
- `scripts/dev.sh rpm` and `scripts/rpmtest.sh <folder>` — the packages and their checks.
- `scripts/kinoite.sh` — the tests and the dependencies on the Kinoite image; this is what CI runs.

`dev.sh build`, `test` and `install` assemble `build/root` again: do not run them while a `sandbox.sh` session is open,
because it uses that folder and would go back to Breeze.

Do not open more than four `sandbox.sh` sessions at once, counting those of the sibling projects. With more,
`plasmashell`, `kwin_wayland`, `plasmacenter` and the QML gallery have crashed within the same second, with and without
Aerro. In the gallery the fault was in `libnvidia-eglcore.so`; for the others it is an assumption, as `plasmashell` crashed in
the same drawing thread. After a crash, first repeat that part alone.

## Rules

- Changes in the look are tested in `sandbox.sh`, never in the user's session. `apply`, `unapply` and `install` only when
  they ask for it.
- Everything in the repository is in English: code, comments, documentation, scripts and commit messages.
- Nothing from Microsoft: no artwork, fonts or trademarks.
- No fixed colours: everything comes from the KDE colour scheme, so that it follows dark mode and the accent.

## Union (the CSS)

It is not browser CSS. What has been checked with 6.8.4:

- The style is chosen with `widgetStyle=Union` and `unionStyle=aerro`, both under `[KDE]` in kdeglobals.
  `plasma-apply-lookandfeel` does not know about `unionStyle`: `config/zz-aerro.sh` or `dev.sh apply` set it.
- For variables the **first** definition wins; for rules, the last. That is why `tokens.css` is imported before and
  after Breeze.
- `padding`, `margin` and `inset` with two values are “horizontal, vertical”, the other way round from CSS. Always
  write all four.
- There are no gradients, `calc()`, transitions or `background-image: none` (that is what `blank.svg` is for).
- Images are drawn at 1x and stretched: at a scale of 1.7 a circle comes out octagonal. Dots and handles are made with
  borders. `SANDBOX_SCALE=1.7 SANDBOX_SIZE=3840x2160` shows it.
- If it does not understand a file it goes back to Breeze without showing anything. The error goes to stderr, with
  `union.css`; `gallery.sh` and `desktop.sh` look for it.
- The descendant selector does not reach through tabs, stacks or scroll areas. An exception such as “except in dialogs”
  fails inside them: list where something **does** apply, so that whatever slips through is left as a normal
  control (`buttons.css`, `lists.css`).
- In a `QDialog`, `:highlighted` matches every button.
- The selection has the accent in unfocused windows too. That is why the schemes in `colors/` are those of PlasmaCenter with
  `ChangeSelectionColor=false`: if those change, copy them again.
- Between two rules of different weight the heavier one wins, as in CSS: to undo one of Breeze's with classes
  (`itemdelegate.inside-list.hover-enabled:highlighted`), write its classes too.
- `modify-color(x add|subtract y)` works on the alpha as well: subtract with `rgba(…, 0)`.
- `[colorset="view"]` and `dialogbuttonbox[position="footer"]` are only said by QtQuick. Over what is lighter than the
  window (cards, dialogs) buttons are lighter too: `--aerro-button-raised`.
- The Task Manager is the reference: its windowtest photographs show whether a change here moves something.
- An `inset` with one side at 0 makes menu separators disappear in QtWidgets.
- `UNION_STYLE_NAME=aerro union-ruleinspector --type Button` shows what it resolves to. Its `--style` does not load the
  style. Use `UNION_DISABLE_STYLE_CACHE=1` when testing.

## Dolphin (`config/dolphin*`)

- Everything is configuration: Dolphin is that of Fedora. Its tabs go under the toolbars, and that cannot be changed from here.
- `dolphinui.rc` is that of Dolphin with other toolbars. Dolphin uses the one with the highest `version`, and ours if they are
  the same: when Dolphin raises it, ours stops being used without a word. `test_interface_is_up_to_date` tells.
- Whoever has changed the toolbars or a shortcut of Dolphin has a copy in `~/.local/share/kxmlgui5/dolphin`, which wins.
- An account that has already opened Dolphin has the position of its toolbars in `~/.local/state/dolphinstaterc`: there the
  second one opens to the right of the first. `cp -r /etc/skel/.local ~/`, with Dolphin closed, leaves it as in a new one.
- `dolphin-state` is what Dolphin itself saves, with the panel of places dragged to 145 px. The address starts where the panel
  ends, and that is where the separator after “Crear nuevo” is, in Spanish: in other languages the button has another width.
  Without it, the panel is as wide as its longest name, such as that of a disk. To change it, drag the panel in a new account,
  close Dolphin and copy the `State` line of its `dolphinstaterc`.
- The view (details, and its columns) cannot have a default in `/etc/xdg`: it goes in `/etc/skel`, for new accounts.
- Dolphin writes on the selection with `HighlightedText` unless the style is called `breeze`
  (`usesTranslucentSelection`). That is why the selection is full accent.

## Terminal (`tools/konsole.py`)

- Checked with Konsole 26.12. `config/defaults-konsolerc` makes it change profile with the theme, also with it open. The terminal panel of
  Dolphin takes that of the theme when it opens, and keeps it until it is opened again. It looks for the profiles by `Name`, so do not translate that name.
- Hiding its toolbars by default is not possible from `konsolerc`: that is kept in the state of each user. They only have icons instead.

## Plasma style (`tools/plasma.py`)

- It inherits from Breeze by whole files. If an SVG exists, whatever it lacks is not drawn:
  `test_nothing_of_breeze_is_missing` compares it with the default one.
- It cannot inherit from that of `plasmacenter`, so its surfaces are copied here.
- `widgets/background` has the `blurred` and `blurred-mask` pieces: with them, Plasma blurs the wallpaper behind the
  widgets.
