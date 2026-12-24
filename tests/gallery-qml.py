#!/usr/bin/env python3
"""Abre gallery.qml con el estilo de QML que ponga Plasma, sin fijar ninguno."""

import sys
from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtWidgets import QApplication

app = QApplication(sys.argv)
engine = QQmlApplicationEngine()
engine.addImportPath("/usr/lib64/qt6/qml")
engine.load(QUrl.fromLocalFile(str(Path(__file__).with_name("gallery.qml"))))
sys.exit(app.exec() if engine.rootObjects() else 1)
