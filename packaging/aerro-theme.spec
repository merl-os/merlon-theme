# Paquetes de Aerro. Se crean con: scripts/dev.sh rpm
#
#   aerro-theme            estilo de las aplicaciones, de Plasma y temas globales, para elegirlos
#   aerro-theme-defaults   lo anterior como aspecto de serie de todas las cuentas

Name:           aerro-theme
Version:        0.1.0
Release:        1%{?dist}
Summary:        Flat, rounded look for applications, windows and widgets in Plasma

License:        GPL-3.0-or-later
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3

# El motor que dibuja las aplicaciones. Su CSS todavía cambia entre versiones de Plasma.
Requires:       plasma-union >= 6.8
Requires:       plasma-workspace
# Iconos, decoración de ventanas, fondo, menú Inicio y panel.
Requires:       plasmacenter-desktop

%description
Application style, Plasma style and global themes, light and dark, with flat
surfaces, rounded corners and controls in the accent color. Applications are
drawn by Union, the style engine of KDE, so there is nothing to compile.

%package defaults
Summary:        Makes Aerro the default look of every account
Requires:       %{name} = %{version}-%{release}
Requires:       plasmacenter-defaults

%description defaults
Uses the Aerro global themes for the accounts that have not chosen another one.

%prep
%autosetup

%build
# Nada que compilar.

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
%{_datadir}/union/styles/aerro/
%{_datadir}/plasma/desktoptheme/aerro/
%{_datadir}/plasma/look-and-feel/org.aerro.light/
%{_datadir}/plasma/look-and-feel/org.aerro.dark/
# Lo lee startplasma. No es configuración que haya que editar: se actualiza con el paquete.
%{_sysconfdir}/xdg/plasma-workspace/env/zz-aerro.sh

%files defaults
%{_datadir}/aerro/xdg-defaults/

%changelog
* Thu Dec 24 2026 Aerro <aerro@localhost> - 0.1.0-1
- First version
