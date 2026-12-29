# Merlon Theme

[![CI](https://github.com/merl-os/merlon-theme/actions/workflows/ci.yml/badge.svg)](https://github.com/merl-os/merlon-theme/actions/workflows/ci.yml)

A Plasma theme with the look of Windows 11: windows and apps, widgets and taskbar. It is the default
look of [MerlOS](https://github.com/merl-os/merlon-os), together with the
[Merlon Control Panel](https://github.com/merl-os/merlon-control-panel) (settings, window decoration, icons, Start menu)
and the [Merlon Task Manager](https://github.com/merl-os/merlon-taskmanager).

![The same controls in light and dark](docs/screenshot.png)

| Part | What it changes | Where it is |
| --- | --- | --- |
| App style | Buttons, fields, check boxes, menus, tabs, lists… of QtWidgets and QtQuick | `union/aerro` |
| Plasma style | Taskbar, popups, desktop widgets and their controls | `tools/plasma.py` |
| Dolphin | The file manager with the layout of that of Windows 11: a bar of commands, tabs and details | `config/dolphin*` |
| Colours | Those of the control panel, adjusted so that the selection is readable in unfocused windows | `colors/` |
| Terminal | Colours, font and profiles of Konsole, which change with the theme | `tools/konsole.py` |
| Global themes | “Merlon Light” and “Merlon Dark”, which put it all together | `tools/build.py` |

The icons, the window decoration, the wallpaper and the Start menu are those of `plasmacenter-desktop`, a package of
the control panel that has to be installed.

The theme is shown as Merlon. The packages, the folders and the ids are still called `aerro`, its first name.

## Why Union and not Kvantum

Union is KDE's style engine and comes with Plasma 6.8. A single CSS works for both QtWidgets and QtQuick apps;
Kvantum only draws the former. It follows the colours and the accent of the system, it is already in Kinoite, and
there is no engine of our own to compile and maintain. In exchange, KDE still marks it as “in development”: a new
version of Plasma may require changes to the CSS.

## Try it without installing anything

You need Plasma 6.8 with Union and `plasmacenter-desktop`.

```sh
scripts/dev.sh build
scripts/desktop.sh /tmp/screenshots    # opens a throwaway Plasma and captures it in light and dark
```

## Install it in your account

No rpm-ostree and no reboot:

```sh
scripts/dev.sh install
scripts/dev.sh apply light          # or dark
scripts/dev.sh unapply              # back to the Merlon Breeze theme
scripts/dev.sh uninstall
```

`apply` changes the style, the colours, the icons, the wallpaper and the windows, but not the panel or the widgets you
already have. You may need to close and reopen the apps that are open.

## Packages

```sh
scripts/dev.sh image                # once: prepares the container (needs the network)
scripts/dev.sh rpm
scripts/rpmtest.sh /tmp/rpmtest
scripts/kinoite.sh                  # on the Kinoite image; this is what CI runs
```

- `aerro-theme` installs it so that it can be chosen in System Settings.
- `aerro-theme-defaults` also makes it the default look of every account, lays out Dolphin and makes the terminal use its
  colours. This is the one for the image of a distribution; it needs `plasmacenter-defaults`. Without it, choose the
  “Merlon Light” or “Merlon Dark” profile in Konsole.

Both are `noarch` and are installed next to those of the control panel:

```sh
rpm-ostree install ./aerro-theme-*.noarch.rpm     # on a computer
dnf install ./aerro-theme-*.noarch.rpm            # in the Containerfile of a bootc image
```

## Limitations

- In QtWidgets dialogs, the default button only has the accent when it is focused: Union 6.8 does not say which
  one it is.
- The selected file has the full accent colour, not the soft tone of Windows 11, because many programs write in white
  on top of it.
- The sixteen colours that programs use in the terminal do not follow the accent.
- GTK apps keep their own theme.
- Apps that set their own style, or that run in Flatpak without Union, do not change.

## Licence

GPL-3.0-or-later. It has no artwork, fonts or trademarks from Microsoft, and is not related to Microsoft.
