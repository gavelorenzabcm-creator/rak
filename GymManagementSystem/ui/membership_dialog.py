"""
Assign Membership Dialog - Assign plan to member and record payment
"""
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QDialog, QFormLayout, QComboBox, QLineEdit, QDoubleSpinBox,
                             QDialogButtonBox, QLabel)
from PyQt5.QtCore import Qt

from models.membership_plans import get_all_plans, assign_membership, get_plan
from models.payments import record_payment
from models.members import get_members
from database.db import get_connection


PANEL_STYLE = """
    QWidget { background: #1a1d23; }
    QLabel { color: #e0e0e0; }
    QLineEdit, QComboBox, QDoubleSpinBox {
        padding: 8px; background: #252830; color: #fff;
        border: 1px solid #3d4350; border-radius: 4px;
    }
"""


class AssignMembershipDialog(QDialog):
    def __init__(self, parent=None, member_id=None):
        super().__init__(parent)
        self.member_id = member_id
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Assign / Renew Membership")
        self.setMinimumWidth(450)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.member_combo = QComboBox()
        members = get_members(status=None, limit=500)  # Include expired for renewal
        self.member_combo.addItem("-- Select Member --", None)
        for m in members:
            self.member_combo.addItem(
                f"{m['member_id']} - {m['first_name']} {m['last_name']}",
                m['id']
            )
        self.member_combo.currentIndexChanged.connect(self.on_member_changed)
        layout.addRow("Member *", self.member_combo)

        self.plan_combo = QComboBox()
        plans = get_all_plans()
        self.plan_combo.addItem("-- Select Plan --", None)
        for p in plans:
            self.plan_combo.addItem(
                f"{p['name']} - ₱{p['price']:,.2f}",
                p['id']
            )
        self.plan_combo.currentIndexChanged.connect(self.on_plan_changed)
        layout.addRow("Plan *", self.plan_combo)

        self.amount = QDoubleSpinBox()
        self.amount.setMinimum(0)
        self.amount.setMaximum(999999)
        self.amount.setPrefix("₱ ")
        layout.addRow("Amount Paid *", self.amount)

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

        if self.member_id:
            idx = self.member_combo.findData(self.member_id)
            if idx >= 0:
                self.member_combo.setCurrentIndex(idx)

        self.on_plan_changed()

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def on_member_changed(self):
        pass

    def on_plan_changed(self):
        plan_id = self.plan_combo.currentData()
        if plan_id:
            p = get_plan(plan_id)
            if p:
                self.amount.setValue(float(p.get('price', 0)))

    def accept(self):
        from PyQt5.QtWidgets import QMessageBox
        member_id = self.member_combo.currentData()
        plan_id = self.plan_combo.currentData()
        if not member_id or not plan_id:
            QMessageBox.warning(self, "Error", "Select member and plan.")
            return
        p = get_plan(plan_id)
        if not p:
            return
        start_date = datetime.now().date()
        end_date = start_date + timedelta(days=30 * p['duration_months'])

        conn = get_connection()
        try:
            cursor = conn.execute(
                "INSERT INTO member_memberships (member_id, plan_id, start_date, end_date) VALUES (?, ?, ?, ?)",
                (member_id, plan_id, start_date.isoformat(), end_date.isoformat())
            )
            membership_id = cursor.lastrowid
            conn.execute(
                "UPDATE members SET status='active', is_frozen=0, frozen_until=NULL WHERE id=?",
                (member_id,)
            )
            conn.commit()
        finally:
            conn.close()

        user_id = None
        if self.parent() and hasattr(self.parent(), 'user'):
            user_id = self.parent().user.get('id')

        amount = self.amount.value()
        discount = self.discount.value()
        record_payment(
            member_id, amount, self.method.currentText(),
            discount_amount=discount, reference_number=self.reference.text().strip(),
            membership_id=membership_id, received_by=user_id
        )
        super().accept()
