"""
User Management Panel (Admin)
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                             QFormLayout, QMessageBox, QDialogButtonBox, QComboBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from models.auth import get_users, create_user, update_user, change_password, get_activity_logs


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #e0e0e0; }
    QLineEdit, QComboBox {
        padding: 8px; background: #1a1d23; color: #fff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
    QTableWidget { background: #1a1d23; color: #e0e0e0; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""


class UserFormDialog(QDialog):
    def __init__(self, parent=None, user_data=None):
        super().__init__(parent)
        self.user_data = user_data
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Edit User" if self.user_data else "Add User")
        self.setMinimumWidth(400)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.username = QLineEdit()
        self.username.setReadOnly(bool(self.user_data))
        layout.addRow("Username *", self.username)

        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setPlaceholderText("Leave blank to keep current" if self.user_data else "Password *")
        layout.addRow("Password", self.password)

        self.role = QComboBox()
        self.role.addItems(["admin", "staff", "trainer"])
        layout.addRow("Role", self.role)

        self.full_name = QLineEdit()
        layout.addRow("Full Name *", self.full_name)

        self.email = QLineEdit()
        layout.addRow("Email", self.email)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if self.user_data:
            self.username.setText(self.user_data.get('username', ''))
            self.role.setCurrentText(self.user_data.get('role', 'staff'))
            self.full_name.setText(self.user_data.get('full_name', ''))
            self.email.setText(self.user_data.get('email', '') or '')

    def get_data(self):
        return {
            'username': self.username.text().strip(),
            'password': self.password.text(),
            'role': self.role.currentText(),
            'full_name': self.full_name.text().strip(),
            'email': self.email.text().strip()
        }


class UsersPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        header = QHBoxLayout()
        title = QLabel("User Management")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        header.addWidget(title)
        header.addStretch()
        add_btn = QPushButton("Add User")
        add_btn.clicked.connect(self.add_user)
        header.addWidget(add_btn)
        layout.addLayout(header)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Username", "Role", "Full Name", "Email", "Actions"])
        layout.addWidget(self.table)

        log_label = QLabel("Recent Activity")
        log_label.setStyleSheet("font-size: 16px; margin-top: 20px;")
        layout.addWidget(log_label)
        self.log_table = QTableWidget()
        self.log_table.setColumnCount(4)
        self.log_table.setHorizontalHeaderLabels(["Timestamp", "User", "Action", "Details"])
        layout.addWidget(self.log_table)

        self.refresh()

    def refresh(self):
        users = get_users()
        self.table.setRowCount(len(users))
        for i, u in enumerate(users):
            self.table.setItem(i, 0, QTableWidgetItem(u.get('username', '')))
            self.table.setItem(i, 1, QTableWidgetItem(u.get('role', '')))
            self.table.setItem(i, 2, QTableWidgetItem(u.get('full_name', '')))
            self.table.setItem(i, 3, QTableWidgetItem(u.get('email', '') or '-'))
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda c, uid=u['id']: self.edit_user(uid))
            self.table.setCellWidget(i, 4, edit_btn)

        logs = get_activity_logs(limit=50)
        self.log_table.setRowCount(len(logs))
        for i, log in enumerate(logs):
            self.log_table.setItem(i, 0, QTableWidgetItem(str(log.get('timestamp', ''))[:19]))
            self.log_table.setItem(i, 1, QTableWidgetItem(log.get('username', '-')))
            self.log_table.setItem(i, 2, QTableWidgetItem(log.get('action', '')))
            self.log_table.setItem(i, 3, QTableWidgetItem((log.get('details', '') or '-')[:80]))

    def add_user(self):
        dlg = UserFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['username'] or not d['full_name']:
                QMessageBox.warning(self, "Error", "Username and full name required.")
                return
            if not d['password']:
                QMessageBox.warning(self, "Error", "Password required for new user.")
                return
            try:
                create_user(d['username'], d['password'], d['role'], d['full_name'], d['email'])
                QMessageBox.information(self, "Success", "User added.")
                self.refresh()
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed: {e}")

    def edit_user(self, user_id):
        from database.db import execute_query
        u = execute_query("SELECT * FROM users WHERE id = ?", (user_id,), fetch_one=True)
        if not u:
            return
        dlg = UserFormDialog(self, dict(u))
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['full_name']:
                QMessageBox.warning(self, "Error", "Full name required.")
                return
            update_user(user_id, role=d['role'], full_name=d['full_name'], email=d['email'])
            if d['password']:
                change_password(user_id, d['password'])
            QMessageBox.information(self, "Success", "User updated.")
            self.refresh()
