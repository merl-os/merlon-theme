# Valores de Aerro para la sesión de Plasma. Va después de env.sh, que pone los de Fedora.
#
# Los de xdg solo dicen qué estilo de Union usar cuando se elige Union: van los últimos, para
# que cualquier otra configuración los pueda cambiar. Los de xdg-defaults, que solo están si se
# instala aerro-theme-defaults, ponen Aerro como tema de serie: van los primeros. Lo que elija
# cada usuario está en su carpeta y tiene prioridad sobre todo esto.
XDG_CONFIG_DIRS="${XDG_CONFIG_DIRS:-/etc/xdg}:/usr/share/aerro/xdg"
if [ -d /usr/share/aerro/xdg-defaults ]; then
    XDG_CONFIG_DIRS="/usr/share/aerro/xdg-defaults:${XDG_CONFIG_DIRS}"
fi
export XDG_CONFIG_DIRS
