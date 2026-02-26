"""
Backup and Security Panel
"""
import sys
import os
import shutil
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QFileDialog, QMessageBox, QProgressBar)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from config import DATA_DIR, DB_PATH, BACKUP_DIR


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #e0e0e0; }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
"""


class BackupPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Backup & Security")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        layout.addWidget(title)

        info = QLabel("All data is stored locally. Create backups regularly to prevent data loss.")
        info.setStyleSheet("color: #cfd8dc; margin-bottom: 20px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        backup_btn = QPushButton("Create Backup to Folder...")
        backup_btn.clicked.connect(self.create_backup)
        layout.addWidget(backup_btn)

        restore_btn = QPushButton("Restore from Backup...")
        restore_btn.clicked.connect(self.restore_backup)
        layout.addWidget(restore_btn)

        layout.addSpacing(30)

        sec_title = QLabel("Security")
        sec_title.setStyleSheet("font-size: 16px;")
        layout.addWidget(sec_title)

        sec_info = QLabel(
            "• Passwords are encrypted using secure hashing\n"
            "• Sensitive data encryption is enabled\n"
            "• No data is sent over the internet - fully offline\n"
            "• Activity logs track user actions"
        )
        sec_info.setStyleSheet("color: #cfd8dc;")
        sec_info.setWordWrap(True)
        layout.addWidget(sec_info)

        layout.addStretch()

    def create_backup(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Backup Location")
        if not folder:
            return
        try:
            os.makedirs(BACKUP_DIR, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            dest_db = os.path.join(folder, f"gym_backup_{ts}.db")
            dest_data = os.path.join(folder, f"gym_data_{ts}")
            if os.path.exists(DB_PATH):
                shutil.copy2(DB_PATH, dest_db)
            if os.path.exists(DATA_DIR):
                shutil.copytree(DATA_DIR, dest_data, ignore=shutil.ignore_patterns('*.db'))
            QMessageBox.information(
                self, "Backup Complete",
                f"Backup saved to:\n{dest_db}\n{dest_data}"
            )
        except Exception as e:
            QMessageBox.warning(self, "Backup Failed", str(e))

    def restore_backup(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Backup File", "", "Database (*.db)")
        if not path or not os.path.exists(path):
            return
        reply = QMessageBox.question(
            self, "Confirm Restore",
            "Restore will replace current data. Close the app and replace the database file manually for safety. Continue?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                backup_dest = os.path.join(DATA_DIR, f"gym_backup_before_restore_{datetime.now().strftime('%Y%m%d')}.db")
                if os.path.exists(DB_PATH):
                    shutil.copy2(DB_PATH, backup_dest)
                shutil.copy2(path, DB_PATH)
                QMessageBox.information(
                    self, "Restore Complete",
                    "Database restored. Please restart the application."
                )
                from PyQt5.QtWidgets import QApplication
                QApplication.quit()
            except Exception as e:
                QMessageBox.warning(self, "Restore Failed", str(e))

    def refresh(self):
        pass
