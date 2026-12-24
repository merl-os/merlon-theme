# Aerro values for the Plasma session. It goes after env.sh, which sets those of Fedora.
#
# Those in xdg only say which Union style to use when Union is chosen: they go last, so that any
# other configuration can change them. Those in xdg-defaults, which are only there if
# aerro-theme-defaults is installed, make Aerro the default theme: they go first. What each user
# chooses is in their own folder and takes priority over all of this.
XDG_CONFIG_DIRS="${XDG_CONFIG_DIRS:-/etc/xdg}:/usr/share/aerro/xdg"
if [ -d /usr/share/aerro/xdg-defaults ]; then
    XDG_CONFIG_DIRS="/usr/share/aerro/xdg-defaults:${XDG_CONFIG_DIRS}"
fi
export XDG_CONFIG_DIRS
