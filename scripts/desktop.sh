#!/usr/bin/env bash
# Abre el escritorio con Aerro en la sesión desechable de sandbox.sh y lo captura: widgets,
# barra, aplicaciones y ventanas, en claro y oscuro.
#
#   scripts/dev.sh build && scripts/desktop.sh <carpeta>
#
# DESKTOP_APPS="/ruta/programa …" captura además esos programas.
# DESKTOP_PARTS="shell" hace solo una parte: shell (escritorio), apps o more.
set -euo pipefail

if [[ "${1:-}" != "--inside" ]]; then
  OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
  here="$(dirname "${BASH_SOURCE[0]}")"
  session() { # session <tema> <parte>
    SANDBOX_THEME="org.aerro.$1" timeout 60 "${here}/sandbox.sh" "${OUT}" \
      /tmp/app/scripts/desktop.sh --inside "$1" "$2" "${DESKTOP_APPS:-}" >"${OUT}/$1-$2.log" 2>&1 || echo "FALLO: sesión $1 $2 (${OUT}/$1-$2.log)"
  }
  # Cuatro sesiones a la vez como mucho: con más se caen programas al dibujar (ver CLAUDE.md).
  parts=" ${DESKTOP_PARTS:-shell apps more} "
  for variant in light dark; do
    if [[ "${parts}" == *" shell "* ]]; then session "${variant}" shell & fi
    for part in apps more; do
      if [[ "${parts}" == *" ${part} "* ]]; then session "${variant}" "${part}"; fi
    done &
  done
  wait
  failed=0
  declare -A shots=([shell]="desktop widgets start windows" [apps]="dolphin kwrite controls" [more]="dialog qml monitor")
  for shot in $(for part in ${DESKTOP_PARTS:-shell apps more}; do printf "%s\n" {light,dark}-PART | while read -r v; do for s in ${shots[${part}]}; do echo "${v/PART/${s}}"; done; done; done); do
    [[ -s "${OUT}/${shot}.png" ]] || { echo "FALLO: falta ${shot}.png"; failed=1; }
  done
  # Errores al leer nuestro CSS: Union avisa y se queda con lo que entienda.
  ! grep -hE 'union\.css|styles/aerro|desktoptheme/aerro' "${OUT}"/*.log | sort | uniq -c | grep . || failed=1
  exit "${failed}"
fi

name="$2"
unset LIBGL_ALWAYS_SOFTWARE
shot() { timeout 12 spectacle -b -n -f -o "/tmp/out/${name}-$1.png" 2>/dev/null; }
script() { gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell --method org.kde.PlasmaShell.evaluateScript "$1"; }
wait_for() { for _ in {1..60}; do "$@" >/dev/null 2>&1 && return; sleep 0.25; done; return 1; }

mkdir -p "${HOME}"/{Documentos,Imágenes,Música,Descargas,Escritorio}
printf 'XDG_%s_DIR="$HOME/%s"\n' DESKTOP Escritorio DOCUMENTS Documentos PICTURES Imágenes MUSIC Música DOWNLOAD Descargas >"${HOME}/.config/user-dirs.dirs"
printf '#include <stdio.h>\n\nint main(void)\n{\n    puts("hola");\n}\n' >"${HOME}/Documentos/hola.c"
kwriteconfig6 --file plasma-welcomerc --group General --key LastSeenVersion "$(plasmashell --version | grep -oE '[0-9.]+$')"
kbuildsycoca6 >/dev/null 2>&1 || true

# Lo que ha llegado de verdad a la sesión, no lo que pone el tema.
for key in widgetStyle unionStyle; do
  echo "${key}=$(kreadconfig6 --file kdeglobals --group KDE --key "${key}")"
done
echo "estilo de Plasma=$(kreadconfig6 --file plasmarc --group Theme --key name)"

if [[ "$3" == shell ]]; then
  /usr/libexec/kactivitymanagerd >/dev/null 2>&1 &
  plasmashell --no-respawn &
  wait_for script 'print(panels().length)'
  sleep 3
  shot desktop
  script 'const d = desktops()[0];
    d.addWidget("org.kde.plasma.analogclock", 80, 60, 220, 220);
    d.addWidget("org.kde.plasma.notes", 80, 320, 260, 220);
    d.addWidget("org.kde.plasma.calculator", 400, 60, 300, 420);
    d.addWidget("org.kde.plasma.calendar", 740, 60, 360, 420);
    d.addWidget("org.kde.plasma.timer", 80, 580, 260, 140);
    d.addWidget("org.kde.plasma.volume", 1140, 60, 380, 420);' >/dev/null
  sleep 4
  shot widgets
  gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell --method org.kde.PlasmaShell.activateLauncherMenu >/dev/null
  sleep 2
  shot start
  gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell --method org.kde.PlasmaShell.activateLauncherMenu >/dev/null
  # La barra con ventanas abiertas: una con el foco y otras sin él.
  kwrite "${HOME}/Documentos/hola.c" &
  plasma-systemmonitor &
  sleep 2
  dolphin --select "${HOME}/Documentos" &
  sleep 2.5
  shot windows
  exit 0
fi

capture() { # capture <nombre> <segundos> <orden…>
  local shown="$1" delay="$2"
  shift 2
  "$@" &
  local pid=$!
  sleep "${delay}"
  shot "${shown}"
  kill "${pid}" 2>/dev/null || true
  wait "${pid}" 2>/dev/null || true
}
if [[ "$3" == apps ]]; then
  capture dolphin 2.5 dolphin --select "${HOME}/Documentos"
  capture places 2 dolphin --new-window "${HOME}"
  capture kwrite 2.5 kwrite "${HOME}/Documentos/hola.c"
  capture controls 2.5 python3 -I /tmp/app/tests/gallery-widgets.py --live
else
  capture dialog 2 python3 -I /tmp/app/tests/gallery-dialog.py
  capture qml 2.5 python3 -I /tmp/app/tests/gallery-qml.py
  capture monitor 4 plasma-systemmonitor
  for app in $4; do capture "$(basename "${app}")" 3 "${app}"; done
fi
