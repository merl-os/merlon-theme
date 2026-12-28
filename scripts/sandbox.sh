#!/usr/bin/env bash
# Runs a command in a throwaway Plasma session with Aerro applied: virtual KWin, private D-Bus, no
# network or system bus, and an in-memory $HOME. Nothing done inside reaches the real settings
# or the real machine.
#
#   scripts/sandbox.sh <output folder> <command...>
#
# SANDBOX_THEME=org.aerro.dark chooses the global theme (org.aerro.light by default).
# With none it chooses no theme, like an account that has just been created.
# SANDBOX_SCALE=1.7 changes the scale, and SANDBOX_SIZE the size in pixels (1600x900).
# SANDBOX_ROOT=<folder>, with another copy of Aerro, such as the one rpmtest.sh takes from the packages.
# Inside, the repository is at /tmp/app (read only) and the output folder at /tmp/out. If taskmanager
# is next to this repository and already built, it is at /tmp/taskmanager.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ "${1:-}" != "--inside" ]]; then
  OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
  shift
  SANDBOX_ROOT="${SANDBOX_ROOT:-${ROOT}/build/root}"
  [[ -d "${SANDBOX_ROOT}/usr" ]] || { echo "${SANDBOX_ROOT} is missing: scripts/dev.sh build" >&2; exit 1; }
  [[ -e /usr/share/plasma/look-and-feel/org.plasmacenter.light ]] || { echo "plasmacenter-desktop is not installed on this machine" >&2; exit 1; }
  # KWin does not start without a GPU; NVIDIA ones also use nodes of their own.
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

# Crashes in here must not reach the crash handler of the real desktop.
ulimit -c 0
export KDE_DEBUG=1
chmod 700 "${XDG_RUNTIME_DIR}"
# Like an account that has just been created.
cp -rT /etc/skel "${HOME}"
mkdir -p "${HOME}/.config"
export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_TYPE=wayland KDE_FULL_SESSION=true KDE_SESSION_VERSION=6
export QT_FORCE_STDERR_LOGGING=1 LIBGL_ALWAYS_SOFTWARE=1
# The services started by D-Bus (kded, the portal…) inherit this environment. Without a working Qt
# platform they abort, and each abort ends up in the crash log of the real machine.
DBUS_SESSION_BUS_ADDRESS="$(QT_QPA_PLATFORM=offscreen /tmp/app/build/tools/dbus-daemon --session --fork --print-address --address="unix:path=${XDG_RUNTIME_DIR}/bus")"
export DBUS_SESSION_BUS_ADDRESS

# startplasma itself leaves the environment variables and the values of the global theme, as when you
# really sign in; instead of KWin it finds something that only writes down the environment.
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
