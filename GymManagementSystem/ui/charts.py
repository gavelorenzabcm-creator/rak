"""
Charts for Dashboard
"""
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
    from matplotlib.figure import Figure
    from matplotlib import pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

from database.db import execute_query


class RevenueChart:
    def __init__(self):
        if not HAS_MATPLOTLIB:
            from PyQt5.QtWidgets import QLabel
            self.widget = QLabel("Install matplotlib for charts: pip install matplotlib")
            return
        self.fig = Figure(figsize=(8, 3), facecolor='#1a1d23')
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#1a1d23')
        self.ax.tick_params(colors='#cfd8dc')
        self.ax.spines['bottom'].set_color('#333')
        self.ax.spines['top'].set_color('#333')
        self.ax.spines['left'].set_color('#333')
        self.ax.spines['right'].set_color('#333')
        self.widget = FigureCanvasQTAgg(self.fig)
        self.refresh()

    def refresh(self):
        if not HAS_MATPLOTLIB:
            return
        self.ax.clear()
        self.ax.set_facecolor('#1a1d23')
        end = datetime.now().date()
        start = end - timedelta(days=7)
        pay_rows = execute_query(
            """SELECT date(payment_date) as day, COALESCE(SUM(final_amount), 0) as total 
               FROM payments WHERE date(payment_date) BETWEEN ? AND ? 
               GROUP BY date(payment_date)""",
            (start.isoformat(), end.isoformat())
        )
        walk_rows = execute_query(
            """SELECT date(check_in) as day, COALESCE(SUM(amount), 0) as total 
               FROM walk_ins WHERE date(check_in) BETWEEN ? AND ? 
               GROUP BY date(check_in)""",
            (start.isoformat(), end.isoformat())
        )
        merch_rows = execute_query(
            """SELECT date(sale_date) as day, COALESCE(SUM(total_amount), 0) as total 
               FROM merchandise_sales WHERE date(sale_date) BETWEEN ? AND ? 
               GROUP BY date(sale_date)""",
            (start.isoformat(), end.isoformat())
        )
        by_day = {r['day']: r['total'] for r in pay_rows}
        for r in walk_rows:
            d = r['day']
            by_day[d] = by_day.get(d, 0) + r['total']
        for r in merch_rows:
            d = r['day']
            by_day[d] = by_day.get(d, 0) + r['total']
        dates = []
        amounts = []
        for i in range(8):
            d = start + timedelta(days=i)
            dates.append(d.strftime('%a'))
            amounts.append(by_day.get(d.isoformat(), 0))
        self.ax.bar(dates, amounts, color='#00d4aa', edgecolor='#00f5c4')
        self.ax.set_ylabel('Revenue (₱)', color='#cfd8dc')
        self.ax.tick_params(colors='#cfd8dc')
        self.widget.draw()
