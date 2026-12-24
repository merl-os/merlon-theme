#!/usr/bin/env python3
"""A dialog with buttons at different depths: only the one Enter would press has the accent.

    tests/gallery-dialog.py [screenshot.png]

Without a screenshot it leaves the window open. With one it also checks the colours and fails if they are wrong.
"""

import sys

from PyQt6.QtCore import QPoint, QTimer
from PyQt6.QtGui import QPalette
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QDialog, QDialogButtonBox, QGroupBox, QLabel, QLineEdit, QProgressBar, QPushButton,
    QScrollArea, QStackedWidget, QTabWidget, QVBoxLayout, QWidget,
)  # fmt: skip

app = QApplication(sys.argv[:1])
dialog = QDialog()
dialog.setWindowTitle("Save")
column = QVBoxLayout(dialog)
plain: list[QPushButton] = []


def with_button(widget: QWidget, text: str) -> QWidget:
    button = QPushButton(text)
    QVBoxLayout(widget).addWidget(button)
    plain.append(button)
    return widget


column.addWidget(QLabel("Save changes to “hello.c”?"))
column.addWidget(QLineEdit("hello.c"))
column.addWidget(QCheckBox("Do not ask again"))
progress = QProgressBar()
progress.setValue(60)
column.addWidget(progress)
column.addWidget(with_button(QGroupBox("Group"), "In a group"))
tabs = QTabWidget()
tabs.addTab(with_button(QWidget(), "In a tab"), "Tab")
column.addWidget(tabs)
area = QScrollArea()
area.setWidget(with_button(QWidget(), "In a scroll area"))
column.addWidget(area)
stack = QStackedWidget()
stack.addWidget(with_button(QWidget(), "In a stack"))
column.addWidget(stack)
kind = QDialogButtonBox.StandardButton
buttons = QDialogButtonBox(kind.Save | kind.Discard | kind.Cancel)
default = buttons.button(kind.Save)
default.setDefault(True)
plain += [buttons.button(kind.Discard), buttons.button(kind.Cancel)]
column.addWidget(buttons)
dialog.show()
default.setFocus()  # after showing it: before, the focus goes to the first field


def check() -> None:
    image = dialog.grab().toImage()
    accent = app.palette().color(QPalette.ColorRole.Highlight)

    def accented(button: QPushButton) -> bool:
        # There is no text or icon near the left edge.
        color = image.pixelColor(button.mapTo(dialog, QPoint(5, button.height() // 2)))
        return max(abs(color.red() - accent.red()), abs(color.green() - accent.green()), abs(color.blue() - accent.blue())) < 24

    image.save(sys.argv[1])
    wrong = [button.text() for button in plain if accented(button)]
    if not accented(default):
        wrong.append(f"{default.text()} (no accent)")
    print("FAIL in buttons: " + ", ".join(wrong) if wrong else "dialog buttons: ok")
    app.exit(1 if wrong else 0)


if len(sys.argv) > 1:
    QTimer.singleShot(500, check)
sys.exit(app.exec())
