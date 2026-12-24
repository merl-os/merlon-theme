#!/usr/bin/env bash
# Checks the packages built by scripts/dev.sh rpm without installing anything on this machine:
# contents, dependencies and conflicts with the system, and installation in a throwaway container.
#
#   scripts/rpmtest.sh <folder> [--desktop]
#
# With --desktop it also takes screenshots of the desktop with what the packages bring.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
IMAGE="localhost/aerro-theme-devcontainer:f45"
mapfile -t rpms < <(find "${ROOT}/build/rpm/RPMS" -name '*.rpm')
failed=0
check() { # check <what> <expected> <actual>
  if [[ "$2" == "$3" ]]; then echo "ok     $1"; else printf 'FAIL   %s: expected "%s", got:\n%s\n' "$1" "$2" "$3" && failed=1; fi
}
check "two packages" 2 "${#rpms[@]}"

payload="${OUT}/root"
rm -rf "${payload}" && mkdir -p "${payload}"
for rpm in "${rpms[@]}"; do (cd "${payload}" && rpm2cpio "${rpm}" | cpio -idm --quiet); done
python3 "${ROOT}/tools/build.py" "${OUT}/expected"
check "they have the same as build.py assembles" "" "$(diff -r "${OUT}/expected" "${payload}" | grep -vE '^(Only in|Sólo en|Solo en) .*(doc|licenses)$' || true)"

# On a copy of the database of this machine, which may already have another version.
rm -rf "${OUT}/rpmdb" && cp -rL "$(rpm --eval '%{_dbpath}')" "${OUT}/rpmdb"
check "dependencies and conflicts with this system" "" \
  "$(LC_ALL=C rpm -U --replacepkgs --test --ignoresize --nosignature --dbpath "${OUT}/rpmdb" "${rpms[@]}" 2>&1 || true)"
rm -rf "${OUT}/rpmdb"

# Real installation and removal. RPM requires a signature, and these have none.
check "install and remove in a container" "" "$(podman run --rm --network=none -v "${ROOT}/build/rpm/RPMS:/rpms:ro,z" "${IMAGE}" bash -c '
  rpm -i --nodeps --nosignature /rpms/*/*.rpm 2>&1
  rpm -V --nodeps aerro-theme aerro-theme-defaults
  rpm -e aerro-theme aerro-theme-defaults 2>&1
  find / -xdev -iname "*aerro*" -not -path "/proc/*" 2>/dev/null' || true)"

if [[ "${2:-}" == --desktop ]]; then
  SANDBOX_ROOT="${payload}" "${ROOT}/scripts/desktop.sh" "${OUT}/desktop" || failed=1
fi
exit "${failed}"
