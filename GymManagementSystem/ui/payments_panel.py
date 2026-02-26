"""
Payments and Billing Panel
"""
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QLineEdit, QComboBox,
                             QDialog, QFormLayout, QMessageBox, QDialogButtonBox,
                             QDoubleSpinBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from models.payments import record_payment, get_member_payments
from models.members import get_members
from models.membership_plans import get_member_active_membership
from utils.receipt import generate_receipt_pdf


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #e0e0e0; }
    QLineEdit, QComboBox, QDoubleSpinBox {
        padding: 8px; background: #1a1d23; color: #fff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
    QTableWidget { background: #1a1d23; color: #ffffff; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""


class PaymentDialog(QDialog):
    def __init__(self, parent=None, member_id=None):
        super().__init__(parent)
        self.member_id = member_id
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Record Payment")
        self.setMinimumWidth(450)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.member_combo = QComboBox()
        members = get_members(status='active', limit=500)
        self.member_combo.addItem("-- Select Member --", None)
        for m in members:
            self.member_combo.addItem(
                f"{m['member_id']} - {m['first_name']} {m['last_name']}",
                m['id']
            )
        layout.addRow("Member *", self.member_combo)

        if self.member_id:
            idx = self.member_combo.findData(self.member_id)
            if idx >= 0:
                self.member_combo.setCurrentIndex(idx)

        self.amount = QDoubleSpinBox()
        self.amount.setMinimum(0)
        self.amount.setMaximum(999999)
        self.amount.setPrefix("₱ ")
        layout.addRow("Amount *", self.amount)

        self.discount = QDoubleSpinBox()
        self.discount.setMinimum(0)
        self.discount.setMaximum(999999)
        self.discount.setPrefix("₱ ")
        layout.addRow("Discount", self.discount)

        self.method = QComboBox()
        self.method.addItems(["cash", "gcash", "card"])
        layout.addRow("Payment Method", self.method)

        self.reference = QLineEdit()
        self.reference.setPlaceholderText("Reference (for GCash/Card)")
        layout.addRow("Reference", self.reference)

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
        mid = self.member_combo.currentData()
        return {
            'member_id': mid,
            'amount': self.amount.value(),
            'discount': self.discount.value(),
            'method': self.method.currentText(),
            'reference': self.reference.text().strip(),
            'notes': self.notes.text().strip(),
            'print_receipt': self.print_receipt.currentText() == "Yes"
        }


class PaymentsPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        header = QHBoxLayout()
        title = QLabel("Payments & Billing")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        header.addWidget(title)
        header.addStretch()
        record_btn = QPushButton("Record Payment")
        record_btn.clicked.connect(self.record_payment)
        header.addWidget(record_btn)
        layout.addLayout(header)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search member for payment history...")
        self.search_input.textChanged.connect(self.search_payments)
        layout.addWidget(self.search_input)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Receipt #", "Member", "Amount", "Discount", "Final", "Method", "Date"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

        self.member_id_filter = None
        self.refresh()

    def search_payments(self):
        text = self.search_input.text().strip()
        if not text:
            self.member_id_filter = None
        else:
            from models.members import get_member_by_member_id
            m = get_member_by_member_id(text)
            self.member_id_filter = m['id'] if m else -1
        self.refresh()

    def refresh(self):
        from database.db import execute_query
        if self.member_id_filter:
            payments = execute_query(
                """SELECT p.*, m.first_name, m.last_name, m.member_id as mem_id 
                   FROM payments p JOIN members m ON p.member_id = m.id 
                   WHERE p.member_id = ? ORDER BY p.payment_date DESC LIMIT 100""",
                (self.member_id_filter,)
            )
        else:
            payments = execute_query(
                """SELECT p.*, m.first_name, m.last_name, m.member_id as mem_id 
                   FROM payments p JOIN members m ON p.member_id = m.id 
                   ORDER BY p.payment_date DESC LIMIT 100"""
            )
        self.table.setRowCount(len(payments))
        for i, p in enumerate(payments):
            self.table.setItem(i, 0, QTableWidgetItem(p.get('receipt_number', '')))
            self.table.setItem(i, 1, QTableWidgetItem(f"{p.get('mem_id', '')} - {p.get('first_name', '')} {p.get('last_name', '')}"))
            self.table.setItem(i, 2, QTableWidgetItem(f"₱{p.get('amount', 0):,.2f}"))
            self.table.setItem(i, 3, QTableWidgetItem(f"₱{p.get('discount_amount', 0):,.2f}"))
            self.table.setItem(i, 4, QTableWidgetItem(f"₱{p.get('final_amount', 0):,.2f}"))
            self.table.setItem(i, 5, QTableWidgetItem(p.get('payment_method', '')))
            self.table.setItem(i, 6, QTableWidgetItem(str(p.get('payment_date', ''))[:19]))

    def record_payment(self):
        dlg = PaymentDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['member_id']:
                QMessageBox.warning(self, "Error", "Select a member.")
                return
            mid = get_member_active_membership(d['member_id'])
            payment_id = record_payment(
                d['member_id'], d['amount'], d['method'],
                discount_amount=d['discount'], reference_number=d['reference'],
                membership_id=mid['id'] if mid else None,
                notes=d['notes'], received_by=self.user.get('id')
            )
            if d['print_receipt'] and payment_id:
                try:
                    path = generate_receipt_pdf(payment_id)
                    if path and os.path.exists(path):
                        os.startfile(path)
                except Exception as e:
                    QMessageBox.warning(self, "Receipt", f"Could not open receipt: {e}")
            QMessageBox.information(self, "Success", "Payment recorded.")
            self.refresh()
