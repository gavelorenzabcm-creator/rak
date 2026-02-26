"""
Main Application Window
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QStackedWidget, QPushButton, QLabel, QScrollArea,
                             QFrame, QSizePolicy)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont

from ui.dashboard import DashboardPanel
from ui.members_panel import MembersPanel
from ui.membership_plans_panel import MembershipPlansPanel
from ui.payments_panel import PaymentsPanel
from ui.attendance_panel import AttendancePanel
from ui.trainers_panel import TrainersPanel
from ui.classes_panel import ClassesPanel
from ui.inventory_panel import InventoryPanel
from ui.reports_panel import ReportsPanel
from ui.users_panel import UsersPanel
from ui.backup_panel import BackupPanel


STYLE = """
    QMainWindow { background: #0f1114; }
    QWidget { background: #0f1114; }
    QScrollArea { border: none; background: transparent; }
    QFrame#sidebar { 
        background: #1a1d23; 
        border-right: 1px solid #252830;
    }
    QPushButton#navBtn { 
        text-align: left; 
        padding: 14px 20px; 
        border: none; 
        background: transparent;
        color: #a0a0a0;
        font-size: 14px;
    }
    QPushButton#navBtn:hover { background: #252830; color: #00d4aa; }
    QPushButton#navBtn:checked { background: #252830; color: #00d4aa; }
    QLabel { color: #e0e0e0; }
"""


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self.setWindowTitle("RAK FitManage - Offline")
        self.setMinimumSize(1200, 700)
        self.resize(1400, 800)
        self.setStyleSheet(STYLE)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar_layout.setSpacing(2)

        logo = QLabel("RAK FitManage")
        logo.setFont(QFont("Segoe UI", 18, QFont.Bold))
        logo.setStyleSheet("color: #00d4aa; padding: 20px;")
        sidebar_layout.addWidget(logo)

        self.nav_buttons = []
        nav_items = [
            ("Dashboard", "dashboard"),
            ("Members", "members"),
            ("Membership Plans", "plans"),
            ("Payments", "payments"),
            ("Attendance", "attendance"),
            ("Trainers", "trainers"),
            ("Classes", "classes"),
            ("Inventory", "inventory"),
            ("Reports", "reports"),
        ]

        for text, key in nav_items:
            btn = QPushButton(text)
            btn.setObjectName("navBtn")
            btn.setCheckable(True)
            btn.setProperty("key", key)
            btn.clicked.connect(lambda checked, k=key: self.show_panel(k))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        if user.get('role') == 'admin':
            admin_items = [
                ("User Management", "users"),
                ("Backup & Security", "backup"),
            ]
            sidebar_layout.addSpacing(20)
            admin_label = QLabel("Administration")
            admin_label.setStyleSheet("color: #cfd8dc; font-size: 11px; padding: 10px 20px;")
            sidebar_layout.addWidget(admin_label)
            for text, key in admin_items:
                btn = QPushButton(text)
                btn.setObjectName("navBtn")
                btn.setCheckable(True)
                btn.setProperty("key", key)
                btn.clicked.connect(lambda checked, k=key: self.show_panel(k))
                sidebar_layout.addWidget(btn)
                self.nav_buttons.append(btn)

        sidebar_layout.addStretch()

        user_label = QLabel(f"👤 {user.get('full_name', 'User')}")
        user_label.setStyleSheet("color: #cfd8dc; font-size: 12px; padding: 20px;")
        sidebar_layout.addWidget(user_label)

        layout.addWidget(sidebar)

        # Content area
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: #0f1114;")

        self.panels = {
            'dashboard': DashboardPanel(self.current_user),
            'members': MembersPanel(self.current_user),
            'plans': MembershipPlansPanel(self.current_user),
            'payments': PaymentsPanel(self.current_user),
            'attendance': AttendancePanel(self.current_user),
            'trainers': TrainersPanel(self.current_user),
            'classes': ClassesPanel(self.current_user),
            'inventory': InventoryPanel(self.current_user),
            'reports': ReportsPanel(self.current_user),
        }
        if user.get('role') == 'admin':
            self.panels['users'] = UsersPanel(self.current_user)
            self.panels['backup'] = BackupPanel(self.current_user)

        for key, panel in self.panels.items():
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setWidget(panel)
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            self.stack.addWidget(scroll)

        layout.addWidget(self.stack, 1)

        self.show_panel('dashboard')

    def show_panel(self, key):
        for btn in self.nav_buttons:
            btn.setChecked(btn.property("key") == key)
        keys = list(self.panels.keys())
        if key in keys:
            idx = keys.index(key)
            self.stack.setCurrentIndex(idx)
            if hasattr(self.panels[key], 'refresh'):
                self.panels[key].refresh()
