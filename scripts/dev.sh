#!/usr/bin/env bash
# Monta, prueba, instala y empaqueta Aerro. No hay nada que compilar.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="localhost/aerro-theme-devcontainer:f45"
STAGE="${ROOT}/build/root"
DATA="${XDG_DATA_HOME:-${HOME}/.local/share}"
# Lo que se instala en la carpeta del usuario: cada cosa es solo de Aerro.
FOLDERS=(color-schemes/AerroLight.colors color-schemes/AerroDark.colors union/styles/aerro plasma/desktoptheme/aerro plasma/look-and-feel/org.aerro.light plasma/look-and-feel/org.aerro.dark)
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
  # sandbox.sh lo usa en el host, que puede no tenerlo.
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
    echo "Para ponértelo: scripts/dev.sh apply light   (o dark)" ;;
  uninstall)
    if [[ "$(kreadconfig6 --file kdeglobals --group KDE --key unionStyle)" == aerro && ! -d /usr/share/union/styles/aerro ]]; then
      echo "Aerro está puesto: primero scripts/dev.sh unapply" >&2
      exit 1
    fi
    for folder in "${FOLDERS[@]}"; do rm -rf "${DATA:?}/${folder}"; done ;;
  apply)
    variant="${1:-light}"
    [[ "${variant}" =~ ^(light|dark)$ ]] || { echo "Uso: scripts/dev.sh apply light|dark" >&2; exit 1; }
    [[ -d "${DATA}/union/styles/aerro" || -d /usr/share/union/styles/aerro ]] || { echo "Falta instalarlo: scripts/dev.sh install" >&2; exit 1; }
    # plasma-apply-lookandfeel no conoce unionStyle. Va antes, para que las aplicaciones lo
    # encuentren cuando reciban el aviso de que ha cambiado el estilo.
    kwriteconfig6 --file kdeglobals --group KDE --key unionStyle aerro
    # Sin --resetLayout: el panel y los widgets se quedan como estén.
    plasma-apply-lookandfeel --apply "org.aerro.${variant}" ;;
  unapply)
    # Vuelve al tema de PlasmaCenter, o al que se diga.
    plasma-apply-lookandfeel --apply "${1:-org.plasmacenter.light}"
    kwriteconfig6 --file kdeglobals --group KDE --key unionStyle --delete ;;
  rpm)
    # Deja los paquetes en build/rpm/RPMS/noarch.
    in_container bash -c '
      set -e
      version=$(rpmspec -q --srpm --qf "%{version}" packaging/aerro-theme.spec)
      rm -rf build/rpm && mkdir -p build/rpm/SOURCES
      tar --exclude=./build --exclude=./.git --exclude=__pycache__ --transform "s,^\.,aerro-theme-$version," -czf "build/rpm/SOURCES/aerro-theme-$version.tar.gz" .
      rpmbuild --define "_topdir $PWD/build/rpm" -ba packaging/aerro-theme.spec'
    find "${ROOT}/build/rpm" -name '*.rpm' ;;
  *)
    cat <<'HELP'
scripts/dev.sh image             crea la imagen con la que se empaqueta
scripts/dev.sh build             monta en build/root lo que se instala
scripts/dev.sh test              monta y pasa las pruebas (no toca la sesión)
scripts/dev.sh install           instala en ~/.local/share, sin aplicarlo
scripts/dev.sh apply light|dark  lo pone en esta sesión
scripts/dev.sh unapply [tema]    vuelve a org.plasmacenter.light, o al tema que se diga
scripts/dev.sh uninstall         lo quita de ~/.local/share
scripts/dev.sh rpm               crea los paquetes en build/rpm
HELP
    ;;
esac
