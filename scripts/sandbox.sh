#!/usr/bin/env bash
# Ejecuta una orden en una sesión de Plasma desechable con Aerro puesto: KWin virtual, D-Bus
# privado, sin red ni bus del sistema y con un $HOME en memoria. Nada de lo que se haga dentro
# llega a la configuración ni al equipo reales.
#
#   scripts/sandbox.sh <carpeta de salida> <orden...>
#
# SANDBOX_THEME=org.aerro.dark elige el tema global (de serie, org.aerro.light).
# Con none no elige ninguno, como una cuenta recién creada.
# SANDBOX_SCALE=1.7 cambia la escala, y SANDBOX_SIZE, el tamaño en píxeles (1600x900).
# SANDBOX_ROOT=<carpeta>, con otra copia de Aerro, como la que saca rpmtest.sh de los paquetes.
# Dentro, el repositorio está en /tmp/app (solo lectura) y la carpeta de salida en /tmp/out. Si al
# lado está taskmanager ya compilado, se ve en /tmp/taskmanager.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ "${1:-}" != "--inside" ]]; then
  OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
  shift
  SANDBOX_ROOT="${SANDBOX_ROOT:-${ROOT}/build/root}"
  [[ -d "${SANDBOX_ROOT}/usr" ]] || { echo "Falta ${SANDBOX_ROOT}: scripts/dev.sh build" >&2; exit 1; }
  [[ -e /usr/share/plasma/look-and-feel/org.plasmacenter.light ]] || { echo "Falta plasmacenter-desktop en este equipo" >&2; exit 1; }
  # KWin no arranca sin GPU; las de NVIDIA usan además sus propios nodos.
  gpu=()
  for device in /dev/dri /dev/nvidia*; do
    [[ -e "${device}" ]] && gpu+=(--dev-bind "${device}" "${device}")
  done
  exec bwrap --ro-bind / / \
    --overlay-src /etc --overlay-src "${SANDBOX_ROOT}/etc" --ro-overlay /etc \
    --overlay-src /usr --overlay-src "${SANDBOX_ROOT}/usr" --ro-overlay /usr \
    --dev /dev "${gpu[@]}" --proc /proc \
    --tmpfs /tmp --tmpfs /run/user --dir "/run/user/${UID}" --tmpfs /run/dbus \
    --tmpfs /var/home --dir /var/home/sandbox \
    --ro-bind "${ROOT}" /tmp/app --bind "${OUT}" /tmp/out \
    --ro-bind-try "${ROOT}/../merlon-taskmanager/build" /tmp/taskmanager \
    --ro-bind /dev/null /usr/share/dbus-1/services/org.kde.kdeconnect.service \
    --unshare-pid --unshare-net --unshare-ipc --die-with-parent --new-session \
    --clearenv --setenv PATH /usr/bin --setenv LANG "${LANG:-C.UTF-8}" \
    --setenv SANDBOX_THEME "${SANDBOX_THEME:-org.aerro.light}" \
    --setenv SANDBOX_SIZE "${SANDBOX_SIZE:-1600x900}" --setenv SANDBOX_SCALE "${SANDBOX_SCALE:-1}" \
    --setenv HOME /var/home/sandbox --setenv XDG_RUNTIME_DIR "/run/user/${UID}" \
    --chdir /tmp/out /tmp/app/scripts/sandbox.sh --inside "$@"
fi
shift

# Las caídas de aquí dentro no deben llegar al gestor de fallos del escritorio real.
ulimit -c 0
export KDE_DEBUG=1
chmod 700 "${XDG_RUNTIME_DIR}"
mkdir -p "${HOME}/.config"
export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_TYPE=wayland KDE_FULL_SESSION=true KDE_SESSION_VERSION=6
export QT_FORCE_STDERR_LOGGING=1 LIBGL_ALWAYS_SOFTWARE=1
# Los servicios que arranca D-Bus (kded, el portal…) heredan este entorno. Sin una plataforma de Qt
# que funcione abortan, y cada aborto queda en el registro de fallos del equipo real.
DBUS_SESSION_BUS_ADDRESS="$(QT_QPA_PLATFORM=offscreen /tmp/app/build/tools/dbus-daemon --session --fork --print-address --address="unix:path=${XDG_RUNTIME_DIR}/bus")"
export DBUS_SESSION_BUS_ADDRESS

# El propio startplasma deja las variables de entorno y los valores del tema global, como en un
# inicio de sesión de verdad; en lugar de KWin encuentra algo que solo apunta el entorno.
mkdir -p /tmp/fake-bin
printf '#!/bin/sh\nenv | grep -E "^(XDG_CONFIG_DIRS|QSG_)" >/tmp/session-env\nexit 1\n' >/tmp/fake-bin/kwin_wayland_wrapper
chmod +x /tmp/fake-bin/kwin_wayland_wrapper
[[ "${SANDBOX_THEME}" == none ]] || kwriteconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage "${SANDBOX_THEME}"
env -u KDE_FULL_SESSION PATH="/tmp/fake-bin:${PATH}" timeout 5 startplasma-wayland >/tmp/startplasma.log 2>&1 || true
while IFS= read -r line; do export "${line?}"; done < <(cat /tmp/session-env || cat /tmp/startplasma.log >&2)

export WAYLAND_DISPLAY=wayland-sandbox QT_QPA_PLATFORM=wayland
env -u WAYLAND_DISPLAY -u QT_QPA_PLATFORM -u LIBGL_ALWAYS_SOFTWARE KWIN_SCREENSHOT_NO_PERMISSION_CHECKS=1 \
  kwin_wayland --virtual --width "${SANDBOX_SIZE%x*}" --height "${SANDBOX_SIZE#*x}" --no-lockscreen --socket "${WAYLAND_DISPLAY}" >/tmp/kwin.log 2>&1 &
for _ in {1..100}; do
  [[ -S "${XDG_RUNTIME_DIR}/${WAYLAND_DISPLAY}" ]] && break
  sleep 0.1
done
[[ -S "${XDG_RUNTIME_DIR}/${WAYLAND_DISPLAY}" ]] || { cat /tmp/kwin.log >&2; exit 1; }
gdbus call --session --dest org.freedesktop.DBus --object-path /org/freedesktop/DBus \
  --method org.freedesktop.DBus.UpdateActivationEnvironment \
  "{'WAYLAND_DISPLAY': '${WAYLAND_DISPLAY}', 'QT_QPA_PLATFORM': 'wayland'}" >/dev/null
if [[ "${SANDBOX_SCALE}" != 1 ]]; then
  KSCREEN_BACKEND_INPROCESS=1 kscreen-doctor "output.1.scale.${SANDBOX_SCALE}" >/tmp/kscreen.log 2>&1 || cat /tmp/kscreen.log >&2
fi
"$@"
