# Packages of Aerro. Built with scripts/dev.sh rpm
#
#   aerro-theme            app style, Plasma style and global themes, to choose from
#   aerro-theme-defaults   the above as the default look of every account, and the layout of Dolphin

Name:           aerro-theme
Version:        0.1.0
Release:        5%{?dist}
Summary:        Flat, rounded look for applications, windows and widgets in Plasma

License:        GPL-3.0-or-later
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3

# The engine that draws the apps. Its CSS still changes between versions of Plasma.
Requires:       plasma-union >= 6.8
Requires:       plasma-workspace
# Icons, window decoration, wallpaper, Start menu and panel.
Requires:       plasmacenter-desktop
# That of the terminal.
Requires:       google-droid-sans-mono-fonts

%description
Application style, Plasma style and global themes, light and dark, with flat
surfaces, rounded corners and controls in the accent color. Applications are
drawn by Union, the style engine of KDE, so there is nothing to compile.

%package defaults
Summary:        Makes Merlon the default look of every account
Requires:       %{name} = %{version}-%{release}
Requires:       plasmacenter-defaults

%description defaults
Uses the Merlon global themes for the accounts that have not chosen another one,
and lays out Dolphin, the file manager, as that of Windows 11.

%prep
%autosetup

%build
# Nothing to compile.

%install
PYTHONDONTWRITEBYTECODE=1 python3 tools/build.py %{buildroot}

%check
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_files.py %{buildroot}

%files
%license LICENSE
%doc README.md
%dir %{_datadir}/aerro
%{_datadir}/aerro/xdg/
%{_datadir}/color-schemes/AerroLight.colors
%{_datadir}/color-schemes/AerroDark.colors
%{_datadir}/konsole/
%{_datadir}/union/styles/aerro/
%{_datadir}/plasma/desktoptheme/aerro/
%{_datadir}/plasma/look-and-feel/org.aerro.light/
%{_datadir}/plasma/look-and-feel/org.aerro.dark/
# Read by startplasma. It is not configuration to be edited: it is updated with the package.
%{_sysconfdir}/xdg/plasma-workspace/env/zz-aerro.sh

%files defaults
%{_datadir}/aerro/xdg-defaults/
%dir %{_datadir}/kxmlgui5
%dir %{_datadir}/kxmlgui5/dolphin
%{_datadir}/kxmlgui5/dolphin/dolphinui.rc
# Only for new accounts.
%dir %{_sysconfdir}/skel/.local
%dir %{_sysconfdir}/skel/.local/share
%{_sysconfdir}/skel/.local/share/dolphin/
%dir %{_sysconfdir}/skel/.local/state
%{_sysconfdir}/skel/.local/state/dolphinstaterc

%changelog
* Tue Dec 29 2026 Merlon - 0.1.0-5
- The terminal uses Droid Sans Mono

* Mon Dec 28 2026 Merlon - 0.1.0-4
- Colours and profiles for the terminal, light and dark

* Mon Dec 28 2026 Merlon - 0.1.0-3
- Dolphin has the layout of the file manager of Windows 11

* Fri Dec 25 2026 Merlon - 0.1.0-2
- The theme is called Merlon

* Thu Dec 24 2026 Aerro <aerro@localhost> - 0.1.0-1
- First version
