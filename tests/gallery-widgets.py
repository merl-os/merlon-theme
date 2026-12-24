#!/usr/bin/env python3
"""Every QtWidgets control in one window, and its states, saved as PNG.

    tests/gallery-widgets.py <output without .png>
    tests/gallery-widgets.py --live      # leaves the window open

Launched by scripts/gallery.sh and scripts/desktop.sh, which prepare the environment.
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
    """Like many KDE programs: the style paints the background of the row, and the program the text."""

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
    for text, name, keys in (("New window", "window-new", "Ctrl+N"), ("Open…", "document-open", "Ctrl+O")):
        action = QAction(icon(name), text, window)
        action.setShortcut(keys)
        menu.addAction(action)
    menu.addSeparator()
    shown = menu.addAction("Show hidden")
    shown.setCheckable(True)
    shown.setChecked(True)
    menu.addMenu("Recent").addAction("one")
    menu.addAction("Not available").setEnabled(False)


def controls() -> QVBoxLayout:
    column = QVBoxLayout()
    row = QHBoxLayout()
    apply, cancel, hovered, off = (QPushButton(t) for t in ("Apply", "Cancel", "Hovered", "Disabled"))
    apply.setDefault(True)
    off.setEnabled(False)
    under_mouse(hovered)
    for button in (apply, cancel, hovered, off):
        row.addWidget(button)
    column.addLayout(row)

    row = QHBoxLayout()
    checked = QPushButton("Pressed")
    checked.setCheckable(True)
    checked.setChecked(True)
    flat = QPushButton("Flat")
    flat.setFlat(True)
    with_icon = QPushButton(icon("document-save"), "With icon")
    for button in (checked, flat, with_icon):
        row.addWidget(button)
    column.addLayout(row)

    window.field = QLineEdit("Focused")
    empty = QLineEdit()
    empty.setPlaceholderText("Search…")
    combo = QComboBox()
    combo.addItems(["First option", "Second"])
    editable = QComboBox()
    editable.setEditable(True)
    editable.addItems(["Editable"])
    number = QSpinBox()
    number.setValue(42)
    disabled = QLineEdit("Disabled")
    disabled.setEnabled(False)
    for widget in (window.field, empty, disabled, combo, editable, number):
        column.addWidget(widget)

    for text, state in (("Unchecked", 0), ("Checked", 2), ("Partial", 1)):
        box = QCheckBox(text)
        box.setTristate(state == 1)
        box.setCheckState(Qt.CheckState(state))
        column.addWidget(box)
    one = QRadioButton("One")
    one.setChecked(True)
    column.addWidget(one)
    column.addWidget(QRadioButton("Another"))
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setValue(40)
    column.addWidget(slider)
    progress = QProgressBar()
    progress.setValue(60)
    column.addWidget(progress)
    group = QGroupBox("Group")
    inside = QVBoxLayout(group)
    inside.addWidget(QLabel("Inside a group"))
    inside.addWidget(QCheckBox("Option"))
    column.addWidget(group)
    column.addStretch()
    return column


def views() -> QVBoxLayout:
    column = QVBoxLayout()
    tree = QTreeWidget()
    tree.setHeaderLabels(["Name", "Type", "Size"])
    for i in range(4):
        item = QTreeWidgetItem([f"Folder {i}", "Folder", ""])
        item.setIcon(0, icon("folder"))
        tree.addTopLevelItem(item)
        item.addChild(QTreeWidgetItem(["file.txt", "Text", "2 KB"]))
    tree.topLevelItem(1).setExpanded(True)
    tree.setCurrentItem(tree.topLevelItem(1))
    tree.setColumnWidth(0, 160)
    items = QListWidget()
    items.addItems([f"Item {i}" for i in range(20)])
    items.setCurrentRow(2)
    own = QListWidget()
    own.addItems(["Own text", "Own text, selected", "Own text"])
    own.setItemDelegate(OwnText(own))
    own.setCurrentRow(1)
    own.setMaximumHeight(110)
    for widget in (tree, items, own, QPlainTextEdit("Several lines of text\n" * 12)):
        column.addWidget(widget)
    return column


window = QMainWindow()
window.setWindowTitle("Gallery")
window.resize(1000, 740)
menu = window.menuBar().addMenu("&File")
fill_menu(menu, window)
window.menuBar().addMenu("&Edit")
bar = window.addToolBar("Main")
bar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
bar.addAction(icon("go-previous"), "Back")
grid = bar.addAction(icon("view-grid"), "Icons")
grid.setCheckable(True)
grid.setChecked(True)
bar.addSeparator()
under_mouse(bar.widgetForAction(bar.addAction(icon("edit-find"), "Hovered")))
tabs = QTabWidget()
page = QWidget()
halves = QHBoxLayout(page)
halves.addLayout(controls())
halves.addLayout(views())
for widget, text in ((page, "General"), (QWidget(), "Advanced"), (QWidget(), "About")):
    tabs.addTab(widget, text)
window.setCentralWidget(tabs)
window.statusBar().addWidget(QLabel("5 folders"))
window.show()
window.field.setFocus()
if out == "--live":
    sys.exit(app.exec())
menu.popup(window.mapToGlobal(window.rect().topRight()))
menu.setActiveAction(menu.actions()[1])


def shoot() -> None:
    print("style:", app.style().metaObject().className(), app.style().name())
    window.grab().save(f"{out}.png")
    menu.grab().save(f"{out}-menu.png")
    app.quit()


QTimer.singleShot(700, shoot)
app.exec()
