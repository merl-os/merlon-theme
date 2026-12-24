#!/usr/bin/env bash
# Comprueba los paquetes que deja scripts/dev.sh rpm, sin instalar nada en este equipo:
# contenido, dependencias y conflictos con el sistema, e instalación en un contenedor desechable.
#
#   scripts/rpmtest.sh <carpeta> [--desktop]
#
# Con --desktop captura además el escritorio con lo que traen los paquetes.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
IMAGE="localhost/aerro-theme-devcontainer:f45"
mapfile -t rpms < <(find "${ROOT}/build/rpm/RPMS" -name '*.rpm')
failed=0
check() { # check <qué> <esperado> <obtenido>
  if [[ "$2" == "$3" ]]; then echo "bien   $1"; else printf 'FALLO  %s: se esperaba «%s» y hay:\n%s\n' "$1" "$2" "$3" && failed=1; fi
}
check "dos paquetes" 2 "${#rpms[@]}"

payload="${OUT}/root"
rm -rf "${payload}" && mkdir -p "${payload}"
for rpm in "${rpms[@]}"; do (cd "${payload}" && rpm2cpio "${rpm}" | cpio -idm --quiet); done
python3 "${ROOT}/tools/build.py" "${OUT}/expected"
check "llevan lo mismo que monta build.py" "" "$(diff -r "${OUT}/expected" "${payload}" | grep -vE '^(Only in|Sólo en|Solo en) .*(doc|licenses)$' || true)"

# Sobre una copia de la base de datos de este equipo, que puede tener ya otra versión.
rm -rf "${OUT}/rpmdb" && cp -rL "$(rpm --eval '%{_dbpath}')" "${OUT}/rpmdb"
check "dependencias y conflictos con este sistema" "" \
  "$(LC_ALL=C rpm -U --replacepkgs --test --ignoresize --nosignature --dbpath "${OUT}/rpmdb" "${rpms[@]}" 2>&1 || true)"
rm -rf "${OUT}/rpmdb"

# Instalación real y desinstalación. RPM exige firma, y estos no la llevan.
check "instalar y quitar en un contenedor" "" "$(podman run --rm --network=none -v "${ROOT}/build/rpm/RPMS:/rpms:ro,z" "${IMAGE}" bash -c '
  rpm -i --nodeps --nosignature /rpms/*/*.rpm 2>&1
  rpm -V --nodeps aerro-theme aerro-theme-defaults
  rpm -e aerro-theme aerro-theme-defaults 2>&1
  find / -xdev -iname "*aerro*" -not -path "/proc/*" 2>/dev/null' || true)"

if [[ "${2:-}" == --desktop ]]; then
  SANDBOX_ROOT="${payload}" "${ROOT}/scripts/desktop.sh" "${OUT}/desktop" || failed=1
fi
exit "${failed}"
