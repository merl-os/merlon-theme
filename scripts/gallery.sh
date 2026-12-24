#!/usr/bin/env bash
# Draws the galleries of controls without opening anything on the desktop, and checks the dialog.
#
#   scripts/gallery.sh <folder>
#
# Leaves light.png, dark.png (with -menu) and dialog-*.png. Uses build/root and a throwaway $HOME.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
HOMES="$(mktemp -d)"
trap 'rm -rf "${HOMES}"' EXIT

render() { # render <Light|Dark> <prueba> <salida>
  local home="${HOMES}/$1-$2" icons=PlasmaCenter
  [[ "$1" == Dark ]] && icons=PlasmaCenter-dark
  mkdir -p "${home}/.config" "${home}/.local/share/union/styles"
  ln -s "${ROOT}/build/root/usr/share/union/styles/aerro" "${home}/.local/share/union/styles/aerro"
  {
    cat "${ROOT}/colors/Aerro$1.colors"
    printf '\n[Icons]\nTheme=%s\n[KDE]\nwidgetStyle=Union\nunionStyle=aerro\n' "${icons}"
  } >"${home}/.config/kdeglobals"
  env -i PATH=/usr/bin LANG="${LANG:-C.UTF-8}" HOME="${home}" DBUS_SESSION_BUS_ADDRESS=disabled: XDG_CURRENT_DESKTOP=KDE \
    QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME=kde QT_FORCE_STDERR_LOGGING=1 UNION_DISABLE_STYLE_CACHE=1 \
    timeout 40 python3 -I "${ROOT}/tests/$2.py" "$3" >"${home}/log" 2>&1 || { echo "FAIL: $2 $1"; cat "${home}/log"; return 1; }
  # This is where Union says what it does not understand in the CSS, and then carries on.
  ! grep -h 'union\.css' "${home}/log"
}

pids=()
render Light gallery-widgets "${OUT}/light" & pids+=($!)
render Dark gallery-widgets "${OUT}/dark" & pids+=($!)
render Light gallery-dialog "${OUT}/dialog-light.png" & pids+=($!)
render Dark gallery-dialog "${OUT}/dialog-dark.png" & pids+=($!)
failed=0
for pid in "${pids[@]}"; do wait "${pid}" || failed=1; done
exit "${failed}"
