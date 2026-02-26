"""
Reports Panel
"""
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QComboBox, QDateEdit, QTableWidget, QTableWidgetItem,
                             QFileDialog, QMessageBox)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

from database.db import execute_query
from models.members import get_members_count
from config import DATA_DIR


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #e0e0e0; }
    QComboBox, QDateEdit {
        padding: 8px; background: #1a1d23; color: #fff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
    QTableWidget { background: #1a1d23; color: #e0e0e0; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""


def export_to_pdf(data, headers, title, filepath):
    """Export table data to PDF."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        from reportlab.lib.units import inch
        c = canvas.Canvas(filepath, pagesize=letter)
        width, height = letter
        y = height - inch
        c.setFont("Helvetica-Bold", 16)
        c.drawString(inch, y, title)
        y -= 30
        c.setFont("Helvetica", 10)
        c.drawString(inch, y, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        y -= 40
        col_width = (width - 2 * inch) / len(headers)
        for h in headers:
            c.drawString(inch + headers.index(h) * col_width, y, str(h)[:20])
        y -= 20
        for row in data[:50]:
            for j, cell in enumerate(row):
                c.drawString(inch + j * col_width, y, str(cell)[:20] if cell else "")
            y -= 15
        c.save()
        return True
    except Exception as e:
        return False


def export_to_excel(data, headers, title, filepath):
    """Export to Excel."""
    try:
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.title = title[:31]
        ws.append(headers)
        for row in data:
            ws.append(row)
        wb.save(filepath)
        return True
    except Exception:
        return False


class ReportsPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.current_report_data = []
        self.current_headers = []
        self.current_title = ""
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Reports")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        layout.addWidget(title)

        filter_row = QHBoxLayout()
        self.report_type = QComboBox()
        self.report_type.addItems([
            "Daily Revenue",
            "Monthly Revenue",
            "Active Members",
            "Expired Members",
            "Attendance Report"
        ])
        self.report_type.currentTextChanged.connect(self.run_report)
        filter_row.addWidget(QLabel("Report:"))
        filter_row.addWidget(self.report_type)

        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate())
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        filter_row.addWidget(QLabel("From:"))
        filter_row.addWidget(self.start_date)
        filter_row.addWidget(QLabel("To:"))
        filter_row.addWidget(self.end_date)

        run_btn = QPushButton("Generate")
        run_btn.clicked.connect(self.run_report)
        filter_row.addWidget(run_btn)

        export_btn = QPushButton("Export PDF")
        export_btn.clicked.connect(lambda: self.export("pdf"))
        filter_row.addWidget(export_btn)

        excel_btn = QPushButton("Export Excel")
        excel_btn.clicked.connect(lambda: self.export("excel"))
        filter_row.addWidget(excel_btn)

        layout.addLayout(filter_row)

        self.table = QTableWidget()
        layout.addWidget(self.table)
        self.run_report()

    def run_report(self):
        rtype = self.report_type.currentText()
        start = self.start_date.date().toString("yyyy-MM-dd")
        end = self.end_date.date().toString("yyyy-MM-dd")

        if rtype == "Daily Revenue":
            pay_rows = execute_query(
                """SELECT date(payment_date) as Date, COUNT(*) as Cnt, SUM(final_amount) as Total 
                   FROM payments WHERE date(payment_date) BETWEEN ? AND ? 
                   GROUP BY date(payment_date)""", (start, end)
            )
            walk_rows = execute_query(
                """SELECT date(check_in) as Date, COUNT(*) as Cnt, SUM(amount) as Total 
                   FROM walk_ins WHERE date(check_in) BETWEEN ? AND ? 
                   GROUP BY date(check_in)""",
                (start, end)
            )
            by_date = {}
            for r in pay_rows:
                by_date[r['Date']] = {'cnt': r['Cnt'], 'total': r['Total'] or 0}
            for r in walk_rows:
                d = r['Date']
                if d in by_date:
                    by_date[d]['cnt'] += r['Cnt']
                    by_date[d]['total'] += r['Total'] or 0
                else:
                    by_date[d] = {'cnt': r['Cnt'], 'total': r['Total'] or 0}
            rows = sorted(by_date.items())
            self.current_headers = ["Date", "Transactions", "Total (₱)"]
            self.current_report_data = [[d, v['cnt'], f"{v['total']:,.2f}"] for d, v in rows]
            self.current_title = "Daily Revenue Report (Members + Walk-ins)"

        elif rtype == "Monthly Revenue":
            pay_rows = execute_query(
                """SELECT strftime('%Y-%m', payment_date) as Month, COUNT(*) as Cnt, SUM(final_amount) as Total 
                   FROM payments WHERE date(payment_date) BETWEEN ? AND ? 
                   GROUP BY strftime('%Y-%m', payment_date)""", (start, end)
            )
            walk_rows = execute_query(
                """SELECT strftime('%Y-%m', check_in) as Month, COUNT(*) as Cnt, SUM(amount) as Total 
                   FROM walk_ins WHERE date(check_in) BETWEEN ? AND ? 
                   GROUP BY strftime('%Y-%m', check_in)""",
                (start, end)
            )
            by_month = {}
            for r in pay_rows:
                by_month[r['Month']] = {'cnt': r['Cnt'], 'total': r['Total'] or 0}
            for r in walk_rows:
                m = r['Month']
                if m in by_month:
                    by_month[m]['cnt'] += r['Cnt']
                    by_month[m]['total'] += r['Total'] or 0
                else:
                    by_month[m] = {'cnt': r['Cnt'], 'total': r['Total'] or 0}
            rows = sorted(by_month.items())
            self.current_headers = ["Month", "Transactions", "Total (₱)"]
            self.current_report_data = [[m, v['cnt'], f"{v['total']:,.2f}"] for m, v in rows]
            self.current_title = "Monthly Revenue Report (Members + Walk-ins)"

        elif rtype == "Active Members":
            rows = execute_query(
                """SELECT m.member_id, m.first_name, m.last_name, m.phone, m.status,
                   mm.end_date as membership_ends FROM members m 
                   LEFT JOIN member_memberships mm ON m.id=mm.member_id AND mm.status='active'
                   WHERE m.status='active' ORDER BY m.member_id"""
            )
            self.current_headers = ["Member ID", "First Name", "Last Name", "Phone", "Status", "Membership Ends"]
            self.current_report_data = [[r.get('member_id'), r.get('first_name'), r.get('last_name'),
                                        r.get('phone'), r.get('status'), r.get('membership_ends') or '-'] for r in rows]
            self.current_title = "Active Members Report"

        elif rtype == "Expired Members":
            rows = execute_query(
                """SELECT m.member_id, m.first_name, m.last_name, m.phone, mm.end_date 
                   FROM members m 
                   JOIN member_memberships mm ON m.id=mm.member_id 
                   WHERE mm.status='expired' AND mm.end_date BETWEEN ? AND ?
                   ORDER BY mm.end_date""",
                (start, end)
            )
            self.current_headers = ["Member ID", "First Name", "Last Name", "Phone", "Expired Date"]
            self.current_report_data = [[r.get('member_id'), r.get('first_name'), r.get('last_name'),
                                        r.get('phone'), r.get('end_date')] for r in rows]
            self.current_title = "Expired Members Report"

        else:  # Attendance
            mem_rows = execute_query(
                """SELECT date(check_in) as Date, COUNT(*) as Cnt FROM attendance 
                   WHERE date(check_in) BETWEEN ? AND ? GROUP BY date(check_in)""",
                (start, end)
            )
            walk_rows = execute_query(
                """SELECT date(check_in) as Date, COUNT(*) as Cnt FROM walk_ins 
                   WHERE date(check_in) BETWEEN ? AND ? GROUP BY date(check_in)""",
                (start, end)
            )
            by_date = {}
            for r in mem_rows:
                by_date[r['Date']] = r['Cnt']
            for r in walk_rows:
                d = r['Date']
                by_date[d] = by_date.get(d, 0) + r['Cnt']
            rows = sorted(by_date.items())
            self.current_headers = ["Date", "Check-ins (Members + Walk-ins)"]
            self.current_report_data = [[d, cnt] for d, cnt in rows]
            self.current_title = "Attendance Report"

        self.table.setColumnCount(len(self.current_headers))
        self.table.setHorizontalHeaderLabels(self.current_headers)
        self.table.setRowCount(len(self.current_report_data))
        for i, row in enumerate(self.current_report_data):
            for j, cell in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(cell) if cell else ""))

    def export(self, fmt):
        if not self.current_report_data:
            QMessageBox.warning(self, "Export", "No data to export.")
            return
        ext = ".pdf" if fmt == "pdf" else ".xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "Save Report", "", f"*{ext}")
        if not path:
            return
        if fmt == "pdf":
            ok = export_to_pdf(self.current_report_data, self.current_headers, self.current_title, path)
        else:
            ok = export_to_excel(self.current_report_data, self.current_headers, self.current_title, path)
        if ok:
            QMessageBox.information(self, "Export", f"Report saved to {path}")
        else:
            QMessageBox.warning(self, "Export", "Export failed. Install reportlab/openpyxl.")

    def refresh(self):
        self.run_report()
