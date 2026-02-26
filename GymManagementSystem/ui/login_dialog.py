"""
Login Dialog
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from models.auth import authenticate, log_activity


class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.user = None
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("RAK FitManage - Login")
        # Allow the dialog to scale properly on high-DPI screens
        self.setMinimumSize(420, 360)
        self.resize(440, 380)
        self.setStyleSheet("""
            QDialog { background-color: #1a1d23; }
            QLabel { color: #e0e0e0; font-size: 14px; }
            QLineEdit { 
                padding: 12px; 
                font-size: 14px; 
                border: 1px solid #3d4350; 
                border-radius: 6px; 
                background: #252830;
                color: #fff;
            }
            QLineEdit:focus { border-color: #00d4aa; }
            QPushButton { 
                padding: 12px 24px; 
                font-size: 14px; 
                background: #00d4aa; 
                color: #1a1d23;
                border: none; 
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover { background: #00f5c4; }
            QPushButton:pressed { background: #00b894; }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        title = QLabel("RAK FitManage")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #00d4aa;")
        layout.addWidget(title)

        subtitle = QLabel("Offline Gym Management")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #cfd8dc; font-size: 12px;")
        layout.addWidget(subtitle)
        layout.addSpacing(20)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.do_login)
        layout.addWidget(self.password_input)

        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.do_login)
        layout.addWidget(login_btn)

        self.username_input.setFocus()

    def do_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter username and password.")
            return

        user = authenticate(username, password)
        if not user:
            QMessageBox.warning(self, "Login Failed", "Invalid username or password.")
            return

        self.user = user
        log_activity(user['id'], 'login', f"User {username} logged in")
        self.accept()

    def get_user(self):
        return self.user
