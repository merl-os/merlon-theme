#!/usr/bin/env bash
# Pasa las pruebas de scripts/dev.sh test y mira las dependencias de los paquetes de scripts/dev.sh rpm
# en la imagen de Kinoite, con su Plasma y su Union, en un contenedor desechable. Es lo que pasa la CI,
# cuyo equipo no tiene Plasma. Necesita red.
#
#   scripts/kinoite.sh
#
# KINOITE_IMAGE=<imagen> prueba con otra, como la de la próxima Fedora.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="${KINOITE_IMAGE:-quay.io/fedora-ostree-desktops/kinoite:45}"

# Dentro no hay Podman: lo que sale del otro contenedor tiene que estar ya.
"${ROOT}/scripts/dev.sh" build
podman run --rm -i --tmpfs /tmp:rw,size=1g -v "${ROOT}:/workspace:z" -w /workspace "${IMAGE}" bash -s <<'INSIDE'
set -euo pipefail
. /etc/os-release && echo "${PRETTY_NAME}, $(rpm -q plasma-union)"
mapfile -t rpms < <(find build/rpm/RPMS -name '*.rpm')
((${#rpms[@]} == 2)) || { echo "FALLO  se esperaban dos paquetes y hay ${#rpms[@]}: scripts/dev.sh rpm" >&2; exit 1; }
# Los de plasmacenter salen de otro repositorio; todo lo demás tiene que estar en la imagen.
expected=$'plasmacenter-defaults\nplasmacenter-desktop'
missing="$({ LC_ALL=C rpm -U --test --nosignature "${rpms[@]}" 2>&1 || true; } | sed -n 's/^\t\(.*\) is needed by .*/\1/p' | sort -u)"
if [[ "${missing}" != "${expected}" ]]; then
  printf 'FALLO  dependencias que faltan en la imagen:\n%s\n' "${missing:-(ninguna, y tenían que faltar las de plasmacenter)}"
  exit 1
fi
echo "bien   solo faltan los paquetes de plasmacenter"
# Las galerías están escritas con PyQt.
# Los servidores de Fedora fallan a ratos, mientras se actualizan: se reintenta la descarga del índice, no las pruebas.
for _ in 1 2 3; do dnf makecache >/tmp/log 2>&1 && break || sleep 20; done
dnf install -y --setopt=install_weak_deps=False python3-pyqt6 >/tmp/log 2>&1 || { cat /tmp/log; exit 1; }
export HOME=/tmp/home && mkdir -p "${HOME}"
scripts/dev.sh test
echo "bien   pruebas y galerías"
INSIDE
