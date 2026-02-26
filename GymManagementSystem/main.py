#!/usr/bin/env python3
"""
Offline Gym Management System - Main Entry Point
Fully offline, local database, no internet required.
"""
import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPalette, QColor

from database.db import init_database
from ui.login_dialog import LoginDialog
from ui.main_window import MainWindow


def main():
    # Initialize database
    init_database()

    app = QApplication(sys.argv)
    app.setApplicationName("RAK FitManage")
    app.setStyle("Fusion")

    # Default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Global dark palette with light text to avoid black-on-dark
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#0f1114"))
    palette.setColor(QPalette.WindowText, QColor("#f5f5f5"))
    palette.setColor(QPalette.Base, QColor("#1a1d23"))
    palette.setColor(QPalette.AlternateBase, QColor("#252830"))
    palette.setColor(QPalette.Text, QColor("#ffffff"))
    palette.setColor(QPalette.Button, QColor("#1a1d23"))
    palette.setColor(QPalette.ButtonText, QColor("#f5f5f5"))
    palette.setColor(QPalette.ToolTipBase, QColor("#1a1d23"))
    palette.setColor(QPalette.ToolTipText, QColor("#f5f5f5"))
    app.setPalette(palette)

    login = LoginDialog()
    if login.exec_() != LoginDialog.Accepted:
        sys.exit(0)

    user = login.get_user()
    if not user:
        sys.exit(1)

    window = MainWindow(user)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
