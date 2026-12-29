#!/usr/bin/env bash
# Runs the tests of scripts/dev.sh test and checks the dependencies of the packages of scripts/dev.sh rpm
# on the Kinoite image, with its Plasma and its Union, in a throwaway container. This is what CI runs,
# as its runner has no Plasma. Needs the network.
#
#   scripts/kinoite.sh
#
# KINOITE_IMAGE=<image> tests with another one, such as that of the next Fedora.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="${KINOITE_IMAGE:-quay.io/fedora-ostree-desktops/kinoite:45}"

# There is no Podman inside: what comes out of the other container has to be there already.
"${ROOT}/scripts/dev.sh" build
podman run --rm -i --tmpfs /tmp:rw,size=1g -v "${ROOT}:/workspace:z" -w /workspace "${IMAGE}" bash -s <<'INSIDE'
set -euo pipefail
. /etc/os-release && echo "${PRETTY_NAME}, $(rpm -q plasma-union)"
mapfile -t rpms < <(find build/rpm/RPMS -name '*.rpm')
((${#rpms[@]} == 2)) || { echo "FAIL   expected two packages, got ${#rpms[@]}: scripts/dev.sh rpm" >&2; exit 1; }
# Those of plasmacenter come from another repository, and the font of the terminal from Fedora; everything else has to be
# in the image.
expected=$'google-droid-sans-mono-fonts\nplasmacenter-defaults\nplasmacenter-desktop'
missing="$({ LC_ALL=C rpm -U --test --nosignature "${rpms[@]}" 2>&1 || true; } | sed -n 's/^\t\(.*\) is needed by .*/\1/p' | sort -u)"
if [[ "${missing}" != "${expected}" ]]; then
  printf 'FAIL   dependencies missing from the image:\n%s\n' "${missing:-(none, and the font and those of plasmacenter should be)}"
  exit 1
fi
echo "ok     only the font and the plasmacenter packages are missing"
# The galleries are written with PyQt.
# Fedora servers fail now and then while they are being updated: retry the index download, not the tests.
for _ in 1 2 3; do dnf makecache >/tmp/log 2>&1 && break || sleep 20; done
dnf install -y --setopt=install_weak_deps=False python3-pyqt6 >/tmp/log 2>&1 || { cat /tmp/log; exit 1; }
export HOME=/tmp/home && mkdir -p "${HOME}"
scripts/dev.sh test
echo "ok     tests and galleries"
INSIDE
