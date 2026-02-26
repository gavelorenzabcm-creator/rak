"""
Attendance Panel
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QLineEdit, QComboBox,
                             QDateEdit, QMessageBox, QDialog, QFormLayout, QDialogButtonBox,
                             QDoubleSpinBox)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

from models.attendance import check_in, check_out, get_attendance_logs, get_open_checkin
from models.members import get_member_by_member_id, get_members
from models.walk_ins import (create_walkin, checkout_walkin, delete_walkin,
                             get_walkin_logs, get_open_walkin)
from models.membership_plans import get_member_active_membership
from models.payments import record_payment


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #e0e0e0; }
    QLineEdit, QComboBox, QDateEdit {
        padding: 8px; background: #1a1d23; color: #fff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
    QTableWidget { background: #1a1d23; color: #ffffff; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""


class WalkInDialog(QDialog):
    """Dialog for walk-in registration and payment."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Walk-In")
        self.setMinimumWidth(400)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Visitor name (required)")
        layout.addRow("Name *", self.name_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Optional")
        layout.addRow("Phone", self.phone_input)

        self.amount = QDoubleSpinBox()
        self.amount.setMinimum(0)
        self.amount.setMaximum(99999)
        self.amount.setValue(100)
        self.amount.setPrefix("₱ ")
        layout.addRow("Amount *", self.amount)

        self.method = QComboBox()
        self.method.addItems(["cash", "gcash", "card"])
        layout.addRow("Payment Method", self.method)

        self.notes = QLineEdit()
        self.notes.setPlaceholderText("Optional notes")
        layout.addRow("Notes", self.notes)

        self.print_receipt = QComboBox()
        self.print_receipt.addItems(["Yes", "No"])
        layout.addRow("Print Receipt", self.print_receipt)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self):
        return {
            'name': self.name_input.text().strip(),
            'phone': self.phone_input.text().strip(),
            'amount': self.amount.value(),
            'method': self.method.currentText(),
            'notes': self.notes.text().strip(),
            'print_receipt': self.print_receipt.currentText() == "Yes"
        }


class SessionPaymentDialog(QDialog):
    """Dialog for per-session payment by a registered member without monthly plan."""

    def __init__(self, parent=None, member=None):
        super().__init__(parent)
        self.member = member or {}
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Session Payment")
        self.setMinimumWidth(400)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        # Show member info (read-only)
        member_label = QLabel(
            f"{self.member.get('member_id', '')} - "
            f"{self.member.get('first_name', '')} {self.member.get('last_name', '')}".strip()
        )
        layout.addRow("Member", member_label)

        self.amount = QDoubleSpinBox()
        self.amount.setMinimum(0)
        self.amount.setMaximum(99999)
        self.amount.setValue(100)
        self.amount.setPrefix("₱ ")
        layout.addRow("Session Amount *", self.amount)

        self.method = QComboBox()
        self.method.addItems(["cash", "gcash", "card"])
        layout.addRow("Payment Method", self.method)

        self.notes = QLineEdit()
        self.notes.setPlaceholderText("Optional notes")
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self):
        return {
            'amount': self.amount.value(),
            'method': self.method.currentText(),
            'notes': self.notes.text().strip(),
        }


class AttendancePanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        header = QHBoxLayout()
        title = QLabel("Attendance")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        header.addWidget(title)
        header.addStretch()

        checkin_row = QHBoxLayout()
        self.member_input = QLineEdit()
        self.member_input.setPlaceholderText("Member ID or search name")
        self.member_input.setMinimumWidth(250)
        self.member_input.returnPressed.connect(self.do_checkin)
        checkin_row.addWidget(QLabel("Check In:"))
        checkin_row.addWidget(self.member_input)

        self.checkin_btn = QPushButton("Check In")
        self.checkin_btn.clicked.connect(self.do_checkin)
        checkin_row.addWidget(self.checkin_btn)

        self.checkout_btn = QPushButton("Check Out")
        self.checkout_btn.clicked.connect(self.do_checkout)
        checkin_row.addWidget(self.checkout_btn)

        self.walkin_btn = QPushButton("Walk In")
        self.walkin_btn.setStyleSheet("background: #3498db;")
        self.walkin_btn.clicked.connect(self.do_walkin)
        checkin_row.addWidget(self.walkin_btn)
        header.addLayout(checkin_row)
        layout.addLayout(header)

        filter_row = QHBoxLayout()
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addMonths(-1))
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        filter_row.addWidget(QLabel("From:"))
        filter_row.addWidget(self.start_date)
        filter_row.addWidget(QLabel("To:"))
        filter_row.addWidget(self.end_date)

        today_btn = QPushButton("Today")
        today_btn.clicked.connect(self.show_today)
        filter_row.addWidget(today_btn)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        filter_row.addWidget(refresh_btn)
        layout.addLayout(filter_row)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Type", "ID / Ref", "Name", "Check In", "Check Out", "Info", "Status", "Actions"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.refresh()

    def find_member(self):
        text = self.member_input.text().strip()
        if not text:
            return None
        m = get_member_by_member_id(text)
        if m:
            return m
        members = get_members(search=text, limit=5)
        return members[0] if members else None

    def do_checkin(self):
        m = self.find_member()
        if not m:
            QMessageBox.warning(self, "Error", "Member not found. Enter Member ID or name.")
            return
        open_rec = get_open_checkin(m['id'])
        if open_rec:
            QMessageBox.warning(self, "Already Checked In", f"{m['first_name']} {m['last_name']} is already checked in.")
            return

        # If member has no active membership plan, require a per-session payment
        active_mem = get_member_active_membership(m['id'])
        if not active_mem:
            pay_dlg = SessionPaymentDialog(self, member=m)
            if pay_dlg.exec_() != QDialog.Accepted:
                # User cancelled session payment, abort check-in
                return
            pay_data = pay_dlg.get_data()
            if pay_data['amount'] <= 0:
                QMessageBox.warning(self, "Error", "Enter a valid session amount.")
                return
            user_id = self.user.get('id') if self.user else None
            record_payment(
                m['id'],
                pay_data['amount'],
                pay_data['method'],
                discount_amount=0,
                reference_number="",
                membership_id=None,
                notes=pay_data['notes'] or "Sessional visit",
                received_by=user_id,
            )
        check_in(m['id'])
        QMessageBox.information(self, "Success", f"{m['first_name']} {m['last_name']} checked in.")
        self.member_input.clear()
        self.refresh()

    def do_checkout(self):
        text = self.member_input.text().strip()
        if not text:
            QMessageBox.warning(self, "Error", "Enter Member ID, name, or walk-in name.")
            return

        m = self.find_member()
        if m:
            open_rec = get_open_checkin(m['id'])
            if not open_rec:
                QMessageBox.warning(self, "Error", f"{m['first_name']} {m['last_name']} has no active check-in.")
                return
            check_out(open_rec['id'])
            QMessageBox.information(self, "Success", f"{m['first_name']} {m['last_name']} checked out.")
        else:
            w = get_open_walkin(text)
            if not w:
                QMessageBox.warning(self, "Error", "No active walk-in or member found with that name.")
                return
            checkout_walkin(w['id'])
            QMessageBox.information(self, "Success", f"{w['visitor_name']} checked out.")
        self.member_input.clear()
        self.refresh()

    def do_walkin(self):
        dlg = WalkInDialog(self)
        if dlg.exec_() != QDialog.Accepted:
            return
        d = dlg.get_data()
        if not d['name']:
            QMessageBox.warning(self, "Error", "Enter visitor name.")
            return
        wid = create_walkin(
            d['name'], d['amount'], d['method'],
            phone=d['phone'], notes=d['notes'], received_by=self.user.get('id')
        )
        if d['print_receipt'] and wid:
            try:
                from utils.receipt import generate_walkin_receipt_pdf
                path = generate_walkin_receipt_pdf(wid)
                if path and os.path.exists(path):
                    os.startfile(path)
            except Exception as e:
                QMessageBox.warning(self, "Receipt", f"Could not open receipt: {e}")
        QMessageBox.information(self, "Success", f"{d['name']} checked in. Amount: ₱{d['amount']:,.2f}")
        self.refresh()

    def delete_walkin_record(self, walkin_id: int, name: str):
        """Delete a walk-in record after confirmation."""
        reply = QMessageBox.question(
            self, "Delete Walk-in",
            f"Permanently delete walk-in record for '{name}'?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            delete_walkin(walkin_id)
            QMessageBox.information(self, "Deleted", "Walk-in record deleted.")
            self.refresh()

    def refresh(self):
        start = self.start_date.date().toString("yyyy-MM-dd")
        end = self.end_date.date().toString("yyyy-MM-dd")

        logs = get_attendance_logs(start_date=start, end_date=end, limit=200)
        walkins = get_walkin_logs(start_date=start, end_date=end, limit=200)

        rows = []
        for log in logs:
            rows.append({
                'type': 'Member',
                'id': log.get('mem_id', ''),
                'name': f"{log.get('first_name', '')} {log.get('last_name', '')}".strip(),
                'check_in': log.get('check_in'),
                'check_out': log.get('check_out'),
                'info': log.get('scan_type', 'manual'),
                'row_id': log.get('id'),
            })
        for w in walkins:
            rows.append({
                'type': 'Walk-in',
                'id': w.get('receipt_number', f"#{w.get('id', '')}"),
                'name': w.get('visitor_name', ''),
                'check_in': w.get('check_in'),
                'check_out': w.get('check_out'),
                'info': f"₱{w.get('amount', 0):,.0f}",
                'row_id': w.get('id'),
            })
        rows.sort(key=lambda r: str(r['check_in'] or ''), reverse=True)
        rows = rows[:200]

        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            co = r.get('check_out') or ''
            status = "In Gym" if not co else "Checked Out"
            self.table.setItem(i, 0, QTableWidgetItem(r['type']))
            self.table.setItem(i, 1, QTableWidgetItem(r['id']))
            self.table.setItem(i, 2, QTableWidgetItem(r['name']))
            self.table.setItem(i, 3, QTableWidgetItem(str(r.get('check_in', ''))[:19]))
            self.table.setItem(i, 4, QTableWidgetItem(str(co)[:19] if co else "—"))
            self.table.setItem(i, 5, QTableWidgetItem(r['info']))
            self.table.setItem(i, 6, QTableWidgetItem(status))
            if r['type'] == 'Walk-in':
                del_btn = QPushButton("Delete")
                del_btn.setStyleSheet("background: #e74c3c; padding: 6px 12px; font-size: 12px;")
                del_btn.clicked.connect(lambda checked, wid=r['row_id'], name=r['name']: self.delete_walkin_record(wid, name))
                self.table.setCellWidget(i, 7, del_btn)
            else:
                self.table.setCellWidget(i, 7, None)

    def show_today(self):
        """Quick filter to show only today's attendance."""
        today = QDate.currentDate()
        self.start_date.setDate(today)
        self.end_date.setDate(today)
        self.refresh()
