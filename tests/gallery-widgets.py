#!/usr/bin/env python3
"""Todos los controles de QtWidgets en una ventana, y sus estados, guardados en PNG.

    tests/gallery-widgets.py <salida sin .png>
    tests/gallery-widgets.py --live      # deja la ventana abierta

La lanzan scripts/gallery.sh y scripts/desktop.sh, que preparan el entorno.
"""

import sys

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction, QIcon, QPalette
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow, QMenu,
    QPlainTextEdit, QProgressBar, QPushButton, QRadioButton, QSlider, QSpinBox, QStyle, QStyledItemDelegate,
    QStyleOptionViewItem, QTabWidget, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)  # fmt: skip

out = sys.argv[1]
app = QApplication(sys.argv[:1])
icon = QIcon.fromTheme


class OwnText(QStyledItemDelegate):
    """Como muchos programas de KDE: el estilo pinta el fondo de la fila y el programa, el texto."""

    def paint(self, painter, option, index) -> None:
        option = QStyleOptionViewItem(option)
        self.initStyleOption(option, index)
        option.widget.style().drawPrimitive(QStyle.PrimitiveElement.PE_PanelItemViewItem, option, painter, option.widget)
        role = QPalette.ColorRole
        chosen = option.state & QStyle.StateFlag.State_Selected
        painter.setPen(option.palette.color(QPalette.ColorGroup.Active, role.HighlightedText if chosen else role.Text))
        painter.drawText(option.rect.adjusted(8, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter, index.data())


def under_mouse(widget: QWidget) -> QWidget:
    widget.setAttribute(Qt.WidgetAttribute.WA_UnderMouse)
    return widget


def fill_menu(menu: QMenu, window: QMainWindow) -> None:
    for text, name, keys in (("Nueva ventana", "window-new", "Ctrl+N"), ("Abrir…", "document-open", "Ctrl+O")):
        action = QAction(icon(name), text, window)
        action.setShortcut(keys)
        menu.addAction(action)
    menu.addSeparator()
    shown = menu.addAction("Mostrar ocultos")
    shown.setCheckable(True)
    shown.setChecked(True)
    menu.addMenu("Recientes").addAction("uno")
    menu.addAction("No disponible").setEnabled(False)


def controls() -> QVBoxLayout:
    column = QVBoxLayout()
    row = QHBoxLayout()
    apply, cancel, hovered, off = (QPushButton(t) for t in ("Aplicar", "Cancelar", "Señalado", "Apagado"))
    apply.setDefault(True)
    off.setEnabled(False)
    under_mouse(hovered)
    for button in (apply, cancel, hovered, off):
        row.addWidget(button)
    column.addLayout(row)

    row = QHBoxLayout()
    checked = QPushButton("Pulsado")
    checked.setCheckable(True)
    checked.setChecked(True)
    flat = QPushButton("Plano")
    flat.setFlat(True)
    with_icon = QPushButton(icon("document-save"), "Con icono")
    for button in (checked, flat, with_icon):
        row.addWidget(button)
    column.addLayout(row)

    window.field = QLineEdit("Con el foco")
    empty = QLineEdit()
    empty.setPlaceholderText("Buscar…")
    combo = QComboBox()
    combo.addItems(["Primera opción", "Segunda"])
    editable = QComboBox()
    editable.setEditable(True)
    editable.addItems(["Editable"])
    number = QSpinBox()
    number.setValue(42)
    disabled = QLineEdit("Apagado")
    disabled.setEnabled(False)
    for widget in (window.field, empty, disabled, combo, editable, number):
        column.addWidget(widget)

    for text, state in (("Sin marcar", 0), ("Marcada", 2), ("Parcial", 1)):
        box = QCheckBox(text)
        box.setTristate(state == 1)
        box.setCheckState(Qt.CheckState(state))
        column.addWidget(box)
    one = QRadioButton("Una")
    one.setChecked(True)
    column.addWidget(one)
    column.addWidget(QRadioButton("Otra"))
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setValue(40)
    column.addWidget(slider)
    progress = QProgressBar()
    progress.setValue(60)
    column.addWidget(progress)
    group = QGroupBox("Grupo")
    inside = QVBoxLayout(group)
    inside.addWidget(QLabel("Dentro de un grupo"))
    inside.addWidget(QCheckBox("Opción"))
    column.addWidget(group)
    column.addStretch()
    return column


def views() -> QVBoxLayout:
    column = QVBoxLayout()
    tree = QTreeWidget()
    tree.setHeaderLabels(["Nombre", "Tipo", "Tamaño"])
    for i in range(4):
        item = QTreeWidgetItem([f"Carpeta {i}", "Carpeta", ""])
        item.setIcon(0, icon("folder"))
        tree.addTopLevelItem(item)
        item.addChild(QTreeWidgetItem(["fichero.txt", "Texto", "2 KB"]))
    tree.topLevelItem(1).setExpanded(True)
    tree.setCurrentItem(tree.topLevelItem(1))
    tree.setColumnWidth(0, 160)
    items = QListWidget()
    items.addItems([f"Elemento {i}" for i in range(20)])
    items.setCurrentRow(2)
    own = QListWidget()
    own.addItems(["Texto propio", "Texto propio elegido", "Texto propio"])
    own.setItemDelegate(OwnText(own))
    own.setCurrentRow(1)
    own.setMaximumHeight(110)
    for widget in (tree, items, own, QPlainTextEdit("Texto de varias líneas\n" * 12)):
        column.addWidget(widget)
    return column


window = QMainWindow()
window.setWindowTitle("Galería")
window.resize(1000, 740)
menu = window.menuBar().addMenu("&Archivo")
fill_menu(menu, window)
window.menuBar().addMenu("&Editar")
bar = window.addToolBar("Principal")
bar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
bar.addAction(icon("go-previous"), "Atrás")
grid = bar.addAction(icon("view-grid"), "Iconos")
grid.setCheckable(True)
grid.setChecked(True)
bar.addSeparator()
under_mouse(bar.widgetForAction(bar.addAction(icon("edit-find"), "Señalado")))
tabs = QTabWidget()
page = QWidget()
halves = QHBoxLayout(page)
halves.addLayout(controls())
halves.addLayout(views())
for widget, text in ((page, "General"), (QWidget(), "Avanzado"), (QWidget(), "Acerca de")):
    tabs.addTab(widget, text)
window.setCentralWidget(tabs)
window.statusBar().addWidget(QLabel("5 carpetas"))
window.show()
window.field.setFocus()
if out == "--live":
    sys.exit(app.exec())
menu.popup(window.mapToGlobal(window.rect().topRight()))
menu.setActiveAction(menu.actions()[1])


def shoot() -> None:
    print("estilo:", app.style().metaObject().className(), app.style().name())
    window.grab().save(f"{out}.png")
    menu.grab().save(f"{out}-menu.png")
    app.quit()


QTimer.singleShot(700, shoot)
app.exec()
