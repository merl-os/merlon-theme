#!/usr/bin/env bash
# Opens the desktop with Aerro in the throwaway session of sandbox.sh and takes screenshots: widgets,
# taskbar, apps and windows, in light and dark.
#
#   scripts/dev.sh build && scripts/desktop.sh <folder>
#
# DESKTOP_APPS="/path/to/program …" also takes screenshots of those programs.
# DESKTOP_PARTS="shell" does only one part: shell (desktop), apps or more.
set -euo pipefail

if [[ "${1:-}" != "--inside" ]]; then
  OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
  here="$(dirname "${BASH_SOURCE[0]}")"
  session() { # session <tema> <parte>
    SANDBOX_THEME="org.aerro.$1" timeout 60 "${here}/sandbox.sh" "${OUT}" \
      /tmp/app/scripts/desktop.sh --inside "$1" "$2" "${DESKTOP_APPS:-}" >"${OUT}/$1-$2.log" 2>&1 || echo "FAIL: session $1 $2 (${OUT}/$1-$2.log)"
  }
  # Four sessions at once at most: with more, programs crash while drawing (see CLAUDE.md).
  parts=" ${DESKTOP_PARTS:-shell apps more} "
  for variant in light dark; do
    if [[ "${parts}" == *" shell "* ]]; then session "${variant}" shell & fi
    for part in apps more; do
      if [[ "${parts}" == *" ${part} "* ]]; then session "${variant}" "${part}"; fi
    done &
  done
  wait
  failed=0
  declare -A shots=([shell]="desktop widgets start windows" [apps]="dolphin kwrite konsole controls" [more]="dialog qml monitor")
  for shot in $(for part in ${DESKTOP_PARTS:-shell apps more}; do printf "%s\n" {light,dark}-PART | while read -r v; do for s in ${shots[${part}]}; do echo "${v/PART/${s}}"; done; done; done); do
    [[ -s "${OUT}/${shot}.png" ]] || { echo "FAIL: ${shot}.png is missing"; failed=1; }
  done
  # Errors reading our CSS: Union warns and keeps whatever it understands.
  ! grep -hE 'union\.css|styles/aerro|desktoptheme/aerro' "${OUT}"/*.log | sort | uniq -c | grep . || failed=1
  exit "${failed}"
fi

name="$2"
unset LIBGL_ALWAYS_SOFTWARE
shot() { timeout 12 spectacle -b -n -f -o "/tmp/out/${name}-$1.png" 2>/dev/null; }
script() { gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell --method org.kde.PlasmaShell.evaluateScript "$1"; }
wait_for() { for _ in {1..60}; do "$@" >/dev/null 2>&1 && return; sleep 0.25; done; return 1; }

mkdir -p "${HOME}"/{Documents,Pictures,Music,Downloads,Desktop}
printf 'XDG_%s_DIR="$HOME/%s"\n' DESKTOP Desktop DOCUMENTS Documents PICTURES Pictures MUSIC Music DOWNLOAD Downloads >"${HOME}/.config/user-dirs.dirs"
printf '#include <stdio.h>\n\nint main(void)\n{\n    puts("hello");\n}\n' >"${HOME}/Documents/hello.c"
kwriteconfig6 --file plasma-welcomerc --group General --key LastSeenVersion "$(plasmashell --version | grep -oE '[0-9.]+$')"
kbuildsycoca6 >/dev/null 2>&1 || true

# What has really reached the session, not what the theme sets.
for key in widgetStyle unionStyle; do
  echo "${key}=$(kreadconfig6 --file kdeglobals --group KDE --key "${key}")"
done
echo "Plasma style=$(kreadconfig6 --file plasmarc --group Theme --key name)"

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
  # The taskbar with open windows: one focused and others not.
  kwrite "${HOME}/Documents/hello.c" &
  plasma-systemmonitor &
  sleep 2
  dolphin --select "${HOME}/Documents" &
  sleep 2.5
  shot windows
  exit 0
fi

capture() { # capture <name> <seconds> <command…>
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
  capture dolphin 2.5 dolphin --select "${HOME}/Documents"
  capture places 2 dolphin --new-window "${HOME}"
  capture kwrite 2.5 kwrite "${HOME}/Documents/hello.c"
  capture konsole 2.5 konsole --workdir "${HOME}/Documents"
  capture controls 2.5 python3 -I /tmp/app/tests/gallery-widgets.py --live
else
  capture dialog 2 python3 -I /tmp/app/tests/gallery-dialog.py
  capture qml 2.5 python3 -I /tmp/app/tests/gallery-qml.py
  capture monitor 4 plasma-systemmonitor
  for app in $4; do capture "$(basename "${app}")" 3 "${app}"; done
fi
