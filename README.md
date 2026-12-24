# Aerro

Tema de Plasma con el aspecto de Windows 11: ventanas y aplicaciones, widgets y barra de tareas.
Completa a [PlasmaCenter](../merlon-control-panel) (ajustes, decoración de ventanas, iconos, menú Inicio) y
al [administrador de tareas](../merlon-taskmanager).

| Parte | Qué cambia | Dónde está |
| --- | --- | --- |
| Estilo de las aplicaciones | Botones, campos, casillas, menús, pestañas, listas… de QtWidgets y QtQuick | `union/aerro` |
| Estilo de Plasma | Barra de tareas, paneles emergentes, widgets del escritorio y sus controles | `tools/plasma.py` |
| Colores | Los de PlasmaCenter, con un ajuste para que lo elegido se lea en las ventanas sin foco | `colors/` |
| Temas globales | «Aerro claro» y «Aerro oscuro», que lo reúnen todo | `tools/build.py` |

Los iconos, la decoración de ventanas, el fondo y el menú Inicio son los de
`plasmacenter-desktop`, que tiene que estar instalado.

## Por qué Union y no Kvantum

Union es el motor de estilos de KDE y viene con Plasma 6.8. Un solo CSS vale para las aplicaciones
de QtWidgets y las de QtQuick; Kvantum solo dibuja las primeras. Sigue los colores y el acento del
sistema, ya está en Kinoite y no hay que compilar ni mantener un motor propio. A cambio, KDE todavía
lo marca como «en desarrollo»: una versión nueva de Plasma puede obligar a retocar el CSS.

## Probarlo sin instalar nada

```sh
scripts/dev.sh build
scripts/desktop.sh /tmp/capturas    # abre un Plasma desechable y lo captura en claro y oscuro
```

## Instalarlo en tu cuenta

Sin rpm-ostree ni reiniciar:

```sh
scripts/dev.sh install
scripts/dev.sh apply light          # o dark
scripts/dev.sh unapply              # vuelve al tema de PlasmaCenter
scripts/dev.sh uninstall
```

`apply` cambia el estilo, los colores, los iconos, el fondo y las ventanas, pero no el panel ni los
widgets que tengas puestos. Las aplicaciones abiertas pueden necesitar que las cierres y las abras.

## Paquetes

```sh
scripts/dev.sh rpm
scripts/rpmtest.sh /tmp/rpmtest
scripts/kinoite.sh                  # en la imagen de Kinoite; es lo que pasa la CI
```

- `aerro-theme`: lo instala para que se pueda elegir en Preferencias.
- `aerro-theme-defaults`: además, lo deja como aspecto de serie de todas las cuentas. Es el que
  interesa en una imagen de la distribución; necesita `plasmacenter-defaults`.

Son `noarch`. En la imagen se instalan junto a los de PlasmaCenter:

```sh
rpm-ostree install ./aerro-theme-*.noarch.rpm     # en un equipo
dnf install ./aerro-theme-*.noarch.rpm            # en el Containerfile de una imagen bootc
```

## Limitaciones

- En los diálogos de QtWidgets, el botón predeterminado solo lleva el acento cuando tiene el foco:
  Union 6.8 no dice cuál es.
- El fichero elegido va con el acento completo, no con el tono suave de Windows 11, porque muchos
  programas escriben encima en blanco.
- Las aplicaciones de GTK siguen con su propio tema.
- Las que fijan su estilo (o van en Flatpak sin Union) no cambian.

## Licencia

GPL-3.0-or-later. No lleva dibujos, fuentes ni marcas de Microsoft.
