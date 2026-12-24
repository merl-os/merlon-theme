#!/usr/bin/env python3
"""Un diálogo con botones a distintas profundidades: solo el que pulsaría Intro lleva el acento.

    tests/gallery-dialog.py [captura.png]

Sin captura, deja la ventana abierta. Con ella, comprueba además los colores y falla si no cuadran.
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
dialog.setWindowTitle("Guardar")
column = QVBoxLayout(dialog)
plain: list[QPushButton] = []


def with_button(widget: QWidget, text: str) -> QWidget:
    button = QPushButton(text)
    QVBoxLayout(widget).addWidget(button)
    plain.append(button)
    return widget


column.addWidget(QLabel("¿Guardar los cambios de «hola.c»?"))
column.addWidget(QLineEdit("hola.c"))
column.addWidget(QCheckBox("No volver a preguntar"))
progress = QProgressBar()
progress.setValue(60)
column.addWidget(progress)
column.addWidget(with_button(QGroupBox("Grupo"), "En un grupo"))
tabs = QTabWidget()
tabs.addTab(with_button(QWidget(), "En una pestaña"), "Pestaña")
column.addWidget(tabs)
area = QScrollArea()
area.setWidget(with_button(QWidget(), "En una zona desplazable"))
column.addWidget(area)
stack = QStackedWidget()
stack.addWidget(with_button(QWidget(), "En una pila"))
column.addWidget(stack)
kind = QDialogButtonBox.StandardButton
buttons = QDialogButtonBox(kind.Save | kind.Discard | kind.Cancel)
default = buttons.button(kind.Save)
default.setDefault(True)
plain += [buttons.button(kind.Discard), buttons.button(kind.Cancel)]
column.addWidget(buttons)
dialog.show()
default.setFocus()  # después de mostrarlo: antes, el foco va al primer campo


def check() -> None:
    image = dialog.grab().toImage()
    accent = app.palette().color(QPalette.ColorRole.Highlight)

    def accented(button: QPushButton) -> bool:
        # Cerca del borde izquierdo no hay texto ni icono.
        color = image.pixelColor(button.mapTo(dialog, QPoint(5, button.height() // 2)))
        return max(abs(color.red() - accent.red()), abs(color.green() - accent.green()), abs(color.blue() - accent.blue())) < 24

    image.save(sys.argv[1])
    wrong = [button.text() for button in plain if accented(button)]
    if not accented(default):
        wrong.append(f"{default.text()} (sin acento)")
    print("FALLO en botones: " + ", ".join(wrong) if wrong else "botones del diálogo: bien")
    app.exit(1 if wrong else 0)


if len(sys.argv) > 1:
    QTimer.singleShot(500, check)
sys.exit(app.exec())
