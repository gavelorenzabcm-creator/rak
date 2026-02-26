"""
Members Management Panel
"""
import sys
import os
import shutil
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QLineEdit, QComboBox,
                             QDialog, QFormLayout, QMessageBox, QFileDialog, QDialogButtonBox,
                             QSpinBox, QTextEdit, QDateEdit, QApplication, QDoubleSpinBox)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QPixmap

from config import PHOTOS_DIR
from models.members import (get_members, get_members_count, add_member, update_member,
                            get_member_by_id, delete_member, freeze_member, unfreeze_member)
from models.membership_plans import get_all_plans, assign_membership, get_member_active_membership
from models.members import update_membership_expiry
from ui.membership_dialog import AssignMembershipDialog
from models.payments import record_payment


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #ffffff; }
    QLineEdit, QComboBox, QSpinBox, QDateEdit, QTextEdit {
        padding: 8px; background: #1a1d23; color: #fff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton {
        padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold;
    }
    QPushButton:hover { background: #00f5c4; }
    QPushButton#danger { background: #e74c3c; color: white; }
    QPushButton#secondary { background: #252830; color: #ffffff; }
    QTableWidget { background: #1a1d23; gridline-color: #252830; color: #ffffff; }
    QTableWidget::item { padding: 8px; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""


class MemberFormDialog(QDialog):
    def __init__(self, parent=None, member_data=None):
        super().__init__(parent)
        self.member_data = member_data
        self.photo_path = ""
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Edit Member" if self.member_data else "Add Member")
        self.setMinimumWidth(500)
        self.setStyleSheet(PANEL_STYLE)

        layout = QFormLayout(self)
        layout.setSpacing(12)

        self.first_name = QLineEdit()
        self.first_name.setPlaceholderText("First Name")
        layout.addRow("First Name *", self.first_name)

        self.last_name = QLineEdit()
        self.last_name.setPlaceholderText("Last Name")
        layout.addRow("Last Name *", self.last_name)

        self.email = QLineEdit()
        self.email.setPlaceholderText("Email")
        layout.addRow("Email", self.email)

        self.phone = QLineEdit()
        self.phone.setPlaceholderText("Phone")
        layout.addRow("Phone", self.phone)

        self.address = QLineEdit()
        self.address.setPlaceholderText("Address")
        layout.addRow("Address", self.address)

        self.gender = QComboBox()
        self.gender.addItems(["", "Male", "Female", "Other"])
        layout.addRow("Gender", self.gender)

        self.emergency_contact = QLineEdit()
        self.emergency_contact.setPlaceholderText("Emergency Contact Name")
        layout.addRow("Emergency Contact", self.emergency_contact)

        self.emergency_phone = QLineEdit()
        self.emergency_phone.setPlaceholderText("Emergency Phone")
        layout.addRow("Emergency Phone", self.emergency_phone)

        self.date_of_birth = QDateEdit()
        self.date_of_birth.setCalendarPopup(True)
        self.date_of_birth.setSpecialValueText("Not set")
        layout.addRow("Date of Birth", self.date_of_birth)

        # Yearly registration expiry (default: 1 year from today, editable)
        self.registration_expiry = QDateEdit()
        self.registration_expiry.setCalendarPopup(True)
        self.registration_expiry.setSpecialValueText("Not set")
        self.registration_expiry.setDate(QDate.currentDate().addYears(1))
        layout.addRow("Registration Expiry *", self.registration_expiry)

        # Registration fee (default 500, editable)
        self.registration_fee = QDoubleSpinBox()
        self.registration_fee.setMinimum(0)
        self.registration_fee.setMaximum(999999)
        self.registration_fee.setPrefix("₱ ")
        self.registration_fee.setDecimals(2)
        self.registration_fee.setValue(500.0)
        layout.addRow("Registration Fee *", self.registration_fee)

        # Registration payment method (editable)
        self.registration_method = QComboBox()
        self.registration_method.addItems(["cash", "gcash", "card"])
        layout.addRow("Registration Payment Method *", self.registration_method)

        # Optional reference for non-cash payments
        self.registration_reference = QLineEdit()
        self.registration_reference.setPlaceholderText("Reference (for GCash/Card)")
        layout.addRow("Registration Reference", self.registration_reference)

        photo_row = QHBoxLayout()
        self.photo_btn = QPushButton("Upload Photo")
        self.photo_btn.clicked.connect(self.upload_photo)
        self.photo_label = QLabel("No photo")
        self.photo_label.setStyleSheet("color: #cfd8dc;")
        self.photo_preview = QLabel()
        self.photo_preview.setFixedSize(80, 80)
        self.photo_preview.setStyleSheet("border: 1px solid #444;")
        self.photo_preview.setAlignment(Qt.AlignCenter)
        photo_row.addWidget(self.photo_btn)
        photo_row.addWidget(self.photo_label)
        photo_row.addWidget(self.photo_preview)
        layout.addRow("Photo", photo_row)

        self.notes = QTextEdit()
        self.notes.setMaximumHeight(80)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if self.member_data:
            self.load_data()

    def load_data(self):
        d = self.member_data
        self.first_name.setText(d.get('first_name', ''))
        self.last_name.setText(d.get('last_name', ''))
        self.email.setText(d.get('email', ''))
        self.phone.setText(d.get('phone', ''))
        self.address.setText(d.get('address', ''))
        idx = self.gender.findText(d.get('gender', '') or '')
        self.gender.setCurrentIndex(max(0, idx))
        self.emergency_contact.setText(d.get('emergency_contact', ''))
        self.emergency_phone.setText(d.get('emergency_phone', ''))
        if d.get('date_of_birth'):
            self.date_of_birth.setDate(QDate.fromString(d['date_of_birth'], "yyyy-MM-dd"))
        if d.get('registration_expiry'):
            self.registration_expiry.setDate(QDate.fromString(d['registration_expiry'], "yyyy-MM-dd"))
        if d.get('registration_fee') is not None:
            try:
                self.registration_fee.setValue(float(d.get('registration_fee', 0)))
            except (TypeError, ValueError):
                pass
        self.photo_path = d.get('photo_path', '') or ''
        self.photo_label.setText("Photo set" if self.photo_path else "No photo")
        self.notes.setPlainText(d.get('notes', ''))
        self.set_photo_preview(self.photo_path)

    def upload_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Photo", "", "Images (*.png *.jpg *.jpeg)")
        if path:
            os.makedirs(PHOTOS_DIR, exist_ok=True)
            ext = os.path.splitext(path)[1]
            dest = os.path.join(PHOTOS_DIR, f"member_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}")
            shutil.copy(path, dest)
            self.photo_path = dest
            self.photo_label.setText(os.path.basename(dest))
            self.set_photo_preview(self.photo_path)

    def set_photo_preview(self, path: str):
        if path and os.path.exists(path):
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                self.photo_preview.setPixmap(
                    pixmap.scaled(
                        self.photo_preview.size(),
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                )
                return
        self.photo_preview.setPixmap(QPixmap())

    def get_data(self):
        dob = self.date_of_birth.date().toString("yyyy-MM-dd") if self.date_of_birth.date().year() > 1900 else ""
        reg_expiry = self.registration_expiry.date().toString("yyyy-MM-dd") if self.registration_expiry.date().year() > 1900 else ""
        return {
            'first_name': self.first_name.text().strip(),
            'last_name': self.last_name.text().strip(),
            'email': self.email.text().strip(),
            'phone': self.phone.text().strip(),
            'address': self.address.text().strip(),
            'gender': self.gender.currentText() or '',
            'emergency_contact': self.emergency_contact.text().strip(),
            'emergency_phone': self.emergency_phone.text().strip(),
            'date_of_birth': dob,
            'photo_path': self.photo_path,
            'notes': self.notes.toPlainText().strip(),
            'registration_fee': self.registration_fee.value(),
            'registration_expiry': reg_expiry,
            'registration_method': self.registration_method.currentText(),
            'registration_reference': self.registration_reference.text().strip()
        }


class MembersPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        header = QHBoxLayout()
        title = QLabel("Members")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        header.addWidget(title)
        header.addStretch()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name, ID, phone...")
        self.search_input.setMinimumWidth(250)
        self.search_input.textChanged.connect(self.refresh)
        header.addWidget(self.search_input)
        self.status_filter = QComboBox()
        self.status_filter.addItems(["All", "Active", "Expired", "Frozen", "Inactive"])
        self.status_filter.currentTextChanged.connect(self.refresh)
        header.addWidget(self.status_filter)
        assign_btn = QPushButton("Assign Membership")
        assign_btn.clicked.connect(self.assign_membership)
        header.addWidget(assign_btn)
        add_btn = QPushButton("Add Member")
        add_btn.clicked.connect(self.add_member)
        header.addWidget(add_btn)
        layout.addLayout(header)

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Photo", "Member ID", "Name", "Phone", "Gender", "Status", "Reg Expiry", "Membership", "Actions"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        # Make rows tall enough for photo + buttons
        self.table.verticalHeader().setDefaultSectionSize(60)
        layout.addWidget(self.table)

        self.refresh()

    def refresh(self):
        update_membership_expiry()
        status_map = {"All": None, "Active": "active", "Expired": "expired", "Frozen": "frozen", "Inactive": "inactive"}
        status = status_map.get(self.status_filter.currentText())
        search = self.search_input.text().strip()
        # Load a large number of members and rely on scrolling instead of pagination
        members = get_members(status=status, search=search, limit=10000, offset=0)
        self.table.setRowCount(len(members))
        for i, m in enumerate(members):
            # Photo column (0)
            photo_widget = QLabel()
            photo_widget.setAlignment(Qt.AlignCenter)
            photo_widget.setFixedSize(40, 40)
            photo_path = m.get('photo_path', '')
            if photo_path and os.path.exists(photo_path):
                pixmap = QPixmap(photo_path)
                if not pixmap.isNull():
                    photo_widget.setPixmap(
                        pixmap.scaled(
                            photo_widget.size(),
                            Qt.KeepAspectRatio,
                            Qt.SmoothTransformation
                        )
                    )
            self.table.setCellWidget(i, 0, photo_widget)

            # Text columns
            self.table.setItem(i, 1, QTableWidgetItem(m.get('member_id', '')))
            self.table.setItem(i, 2, QTableWidgetItem(f"{m.get('first_name', '')} {m.get('last_name', '')}"))
            self.table.setItem(i, 3, QTableWidgetItem(m.get('phone', '')))
            self.table.setItem(i, 4, QTableWidgetItem(m.get('gender', '')))
            self.table.setItem(i, 5, QTableWidgetItem(m.get('status', '')))

            # Registration expiry column (6)
            reg_exp = m.get('registration_expiry') or ""
            self.table.setItem(i, 6, QTableWidgetItem(reg_exp if reg_exp else ""))

            active_mem = get_member_active_membership(m['id'])
            mem_text = active_mem['end_date'] if active_mem else "No plan"
            self.table.setItem(i, 7, QTableWidgetItem(str(mem_text) if mem_text else "No plan"))

            # Actions column (8)
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            actions_layout.setSpacing(6)
            edit_btn = QPushButton("Edit")
            delete_btn = QPushButton("Delete")
            delete_btn.setObjectName("danger")
            # Ensure buttons wide enough to show text
            edit_btn.setMinimumWidth(70)
            delete_btn.setMinimumWidth(70)
            edit_btn.clicked.connect(lambda checked, mid=m['id']: self.edit_member(mid))
            delete_btn.clicked.connect(lambda checked, mid=m['id']: self.delete_member_action(mid))
            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(delete_btn)
            actions_layout.addStretch()
            self.table.setCellWidget(i, 8, actions_widget)

        # No pagination controls: the table simply scrolls

    def assign_membership(self):
        dlg = AssignMembershipDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            QMessageBox.information(self, "Success", "Membership assigned and payment recorded.")
            self.refresh()

    def add_member(self):
        dlg = MemberFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            if not data['first_name'] or not data['last_name']:
                QMessageBox.warning(self, "Error", "First and last name required.")
                return
            # Create member record
            member_id = add_member(data)

            # Record initial yearly registration payment for this member
            amount = data.get('registration_fee', 0)
            method = data.get('registration_method', 'cash')
            reference = data.get('registration_reference', '')
            user_id = self.user.get('id') if self.user else None

            if amount and amount > 0:
                record_payment(
                    member_id,
                    amount,
                    method,
                    discount_amount=0,
                    reference_number=reference,
                    membership_id=None,
                    notes="Yearly registration",
                    received_by=user_id
                )

            QMessageBox.information(self, "Success", "Member added successfully and registration payment recorded.")
            self.refresh()

    def edit_member(self, member_id):
        m = get_member_by_id(member_id)
        if not m:
            return
        dlg = MemberFormDialog(self, dict(m))
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            if not data['first_name'] or not data['last_name']:
                QMessageBox.warning(self, "Error", "First and last name required.")
                return
            update_member(member_id, data)
            QMessageBox.information(self, "Success", "Member updated.")
            self.refresh()

    def delete_member_action(self, member_id):
        m = get_member_by_id(member_id)
        if not m:
            return
        full_name = f"{m.get('first_name', '')} {m.get('last_name', '')}".strip()
        msg = QMessageBox.question(
            self,
            "Delete Member",
            f"Are you sure you want to delete member:\n{full_name or m.get('member_id', '')}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if msg == QMessageBox.Yes:
            delete_member(member_id)
            QMessageBox.information(self, "Deleted", "Member has been permanently deleted.")
            self.refresh()
