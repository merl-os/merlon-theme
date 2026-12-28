#!/usr/bin/env bash
# Assembles, tests, installs and packages Aerro. There is nothing to compile.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="localhost/aerro-theme-devcontainer:f45"
STAGE="${ROOT}/build/root"
DATA="${XDG_DATA_HOME:-${HOME}/.local/share}"
# What gets installed in the user's folder: each of these belongs to Aerro only.
FOLDERS=(color-schemes/AerroLight.colors color-schemes/AerroDark.colors union/styles/aerro plasma/desktoptheme/aerro plasma/look-and-feel/org.aerro.light plasma/look-and-feel/org.aerro.dark konsole/Merlon{Light,Dark}.{colorscheme,profile})
export PYTHONDONTWRITEBYTECODE=1

in_container() {
  podman image exists "${IMAGE}" || build_image
  podman run --rm --network=none --userns=keep-id --cap-drop=ALL --security-opt=no-new-privileges:true \
    --tmpfs /tmp:rw,nosuid,nodev,size=1g -e HOME=/tmp/dev-home \
    -v "${ROOT}:/workspace:z" -w /workspace "${IMAGE}" bash -c 'mkdir -p "$HOME" && exec "$@"' -- "$@"
}
build_image() { podman build -t "${IMAGE}" -f "${ROOT}/.devcontainer/Containerfile" "${ROOT}/.devcontainer"; }
build() {
  python3 "${ROOT}/tools/build.py" "${STAGE}"
  # sandbox.sh uses it on the host, which may not have it.
  [[ -x "${ROOT}/build/tools/dbus-daemon" ]] || in_container install -D /usr/bin/dbus-daemon build/tools/dbus-daemon
}

cmd="${1:-help}"
shift || true
case "${cmd}" in
  image) build_image ;;
  build) build ;;
  test)
    build
    failed=0
    python3 "${ROOT}/tests/test_files.py" "${STAGE}" & files=$!
    python3 "${ROOT}/tests/test_cascade.py" "${STAGE}" & cascade=$!
    "${ROOT}/scripts/gallery.sh" "${ROOT}/build/gallery" & gallery=$!
    for pid in "${files}" "${cascade}" "${gallery}"; do wait "${pid}" || failed=1; done
    exit "${failed}" ;;
  install)
    build
    for folder in "${FOLDERS[@]}"; do
      rm -rf "${DATA:?}/${folder}"
      mkdir -p "$(dirname "${DATA}/${folder}")"
      cp -r "${STAGE}/usr/share/${folder}" "${DATA}/${folder}"
      echo "${DATA}/${folder}"
    done
    echo "To apply it: scripts/dev.sh apply light   (or dark)" ;;
  uninstall)
    if [[ "$(kreadconfig6 --file kdeglobals --group KDE --key unionStyle)" == aerro && ! -d /usr/share/union/styles/aerro ]]; then
      echo "Aerro is in use: run scripts/dev.sh unapply first" >&2
      exit 1
    fi
    for folder in "${FOLDERS[@]}"; do rm -rf "${DATA:?}/${folder}"; done ;;
  apply)
    variant="${1:-light}"
    [[ "${variant}" =~ ^(light|dark)$ ]] || { echo "Usage: scripts/dev.sh apply light|dark" >&2; exit 1; }
    [[ -d "${DATA}/union/styles/aerro" || -d /usr/share/union/styles/aerro ]] || { echo "Install it first: scripts/dev.sh install" >&2; exit 1; }
    # plasma-apply-lookandfeel does not know about unionStyle. It goes first, so that apps
    # find it when they are told that the style has changed.
    kwriteconfig6 --file kdeglobals --group KDE --key unionStyle aerro
    # No --resetLayout: the panel and the widgets stay as they are.
    plasma-apply-lookandfeel --apply "org.aerro.${variant}" ;;
  unapply)
    # Goes back to the PlasmaCenter theme, or to the one given.
    plasma-apply-lookandfeel --apply "${1:-org.plasmacenter.light}"
    kwriteconfig6 --file kdeglobals --group KDE --key unionStyle --delete ;;
  rpm)
    # Leaves the packages in build/rpm/RPMS/noarch.
    in_container bash -c '
      set -e
      version=$(rpmspec -q --srpm --qf "%{version}" packaging/aerro-theme.spec)
      rm -rf build/rpm && mkdir -p build/rpm/SOURCES
      tar --exclude=./build --exclude=./.git --exclude=__pycache__ --transform "s,^\.,aerro-theme-$version," -czf "build/rpm/SOURCES/aerro-theme-$version.tar.gz" .
      rpmbuild --define "_topdir $PWD/build/rpm" -ba packaging/aerro-theme.spec'
    find "${ROOT}/build/rpm" -name '*.rpm' ;;
  *)
    cat <<'HELP'
scripts/dev.sh image             build the image used for packaging
scripts/dev.sh build             assemble in build/root what gets installed
scripts/dev.sh test              assemble and run the tests (does not touch the session)
scripts/dev.sh install           install in ~/.local/share, without applying it
scripts/dev.sh apply light|dark  use it in this session
scripts/dev.sh unapply [theme]   go back to org.plasmacenter.light, or to the given theme
scripts/dev.sh uninstall         remove it from ~/.local/share
scripts/dev.sh rpm               build the packages in build/rpm
HELP
    ;;
esac
