"""
Dashboard Panel
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
                             QGridLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from database.db import execute_query
from models.members import get_members_count
from models.payments import get_revenue_today, get_revenue_month
from models.attendance import get_today_attendance_count
from models.walk_ins import (get_today_walkin_count, get_walkin_revenue_today,
                             get_walkin_revenue_month)
from models.inventory import (get_merchandise_revenue_today,
                              get_merchandise_revenue_month)


class StatCard(QFrame):
    def __init__(self, title, value, icon="", color="#00d4aa"):
        super().__init__()
        self.setStyleSheet("""
            QFrame {
                background: #1a1d23;
                border-radius: 8px;
                border: 1px solid #252830;
            }
        """)
        self.setMinimumHeight(100)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #cfd8dc; font-size: 13px;")
        layout.addWidget(title_lbl)
        self.value_lbl = QLabel(str(value))
        self.value_lbl.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: bold;")
        layout.addWidget(self.value_lbl)


class DashboardPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)

        title = QLabel("Dashboard")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        layout.addWidget(title)

        # Stats grid
        self.stat_cards = []
        stats_layout = QGridLayout()
        self.total_members_card = StatCard("Total Members", "0", color="#00d4aa")
        self.active_card = StatCard("Active Members", "0", color="#00d4aa")
        self.expired_card = StatCard("Expired Members", "0", color="#e74c3c")
        self.today_revenue_card = StatCard("Today's Revenue", "₱0", color="#00d4aa")
        self.month_revenue_card = StatCard("Monthly Revenue", "₱0", color="#3498db")
        self.attendance_card = StatCard("Today's Attendance", "0", color="#9b59b6")

        stats_layout.addWidget(self.total_members_card, 0, 0)
        stats_layout.addWidget(self.active_card, 0, 1)
        stats_layout.addWidget(self.expired_card, 0, 2)
        stats_layout.addWidget(self.today_revenue_card, 1, 0)
        stats_layout.addWidget(self.month_revenue_card, 1, 1)
        stats_layout.addWidget(self.attendance_card, 1, 2)
        layout.addLayout(stats_layout)

        # Simple chart placeholder - revenue summary
        chart_frame = QFrame()
        chart_frame.setStyleSheet("""
            QFrame { background: #1a1d23; border-radius: 8px; border: 1px solid #252830; }
        """)
        chart_frame.setMinimumHeight(200)
        chart_layout = QVBoxLayout(chart_frame)
        chart_title = QLabel("Revenue Summary (Last 7 Days)")
        chart_title.setStyleSheet("color: #e0e0e0; font-size: 16px; padding: 15px;")
        chart_layout.addWidget(chart_title)
        try:
            from ui.charts import RevenueChart
            self.revenue_chart = RevenueChart()
            chart_layout.addWidget(self.revenue_chart.widget)
        except Exception:
            chart_layout.addWidget(QLabel("Chart: Install matplotlib for graphs"))
        layout.addWidget(chart_frame)

        self.refresh()

    def refresh(self):
        total = get_members_count()
        active = get_members_count(status='active')
        expired = get_members_count(status='expired')
        today_rev = (get_revenue_today() + get_walkin_revenue_today()
                     + get_merchandise_revenue_today())
        month_rev = (get_revenue_month() + get_walkin_revenue_month()
                     + get_merchandise_revenue_month())
        attendance = get_today_attendance_count() + get_today_walkin_count()

        cards = [
            self.total_members_card, self.active_card, self.expired_card,
            self.today_revenue_card, self.month_revenue_card, self.attendance_card
        ]
        values = [
            str(total), str(active), str(expired),
            f"₱{today_rev:,.2f}", f"₱{month_rev:,.2f}", str(attendance)
        ]
        for card, val in zip(cards, values):
            card.value_lbl.setText(val)
        if hasattr(self, 'revenue_chart') and hasattr(self.revenue_chart, 'refresh'):
            self.revenue_chart.refresh()
