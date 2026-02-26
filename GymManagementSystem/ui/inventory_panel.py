"""
Inventory and Equipment Panel
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QTabWidget, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QDialogButtonBox,
                             QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

from models.inventory import (get_all_equipment, add_equipment, update_equipment,
                              delete_equipment, get_low_stock_equipment,
                              get_all_inventory_items, add_inventory_item,
                              delete_inventory_item, get_low_stock_items,
                              record_sale, get_sales_logs, delete_sale)


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #f5f5f5; }
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
        padding: 8px; background: #1a1d23; color: #ffffff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
    QTabWidget::pane { background: #1a1d23; border: 1px solid #252830; }
    QTabBar::tab { color: #f5f5f5; padding: 8px 16px; background: #1a1d23; }
    QTabBar::tab:selected { background: #252830; }
    QTabBar::tab:hover { background: #252830; }
    QTableWidget { background: #1a1d23; color: #ffffff; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""


class EquipmentFormDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.data = data
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Edit Equipment" if self.data else "Add Equipment")
        self.setMinimumWidth(450)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.name = QLineEdit()
        self.category = QLineEdit()
        self.condition = QComboBox()
        self.condition.addItems(["excellent", "good", "fair", "poor", "maintenance"])
        self.quantity = QSpinBox()
        self.quantity.setMinimum(1)
        self.quantity.setMaximum(999)
        self.notes = QLineEdit()
        layout.addRow("Name *", self.name)
        layout.addRow("Category", self.category)
        layout.addRow("Condition", self.condition)
        layout.addRow("Quantity", self.quantity)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if self.data:
            self.name.setText(self.data.get('name', ''))
            self.category.setText(self.data.get('category', ''))
            self.condition.setCurrentText(self.data.get('condition', 'good'))
            self.quantity.setValue(self.data.get('quantity', 1))
            self.notes.setText(self.data.get('notes', ''))

    def get_data(self):
        return {
            'name': self.name.text().strip(),
            'category': self.category.text().strip(),
            'condition': self.condition.currentText(),
            'quantity': self.quantity.value(),
            'notes': self.notes.text().strip()
        }


class InventoryFormDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.data = data
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Edit Item" if self.data else "Add Item")
        self.setMinimumWidth(450)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.name = QLineEdit()
        self.category = QLineEdit()
        self.quantity = QSpinBox()
        self.quantity.setMinimum(0)
        self.min_stock = QSpinBox()
        self.min_stock.setMinimum(0)
        self.min_stock.setValue(5)
        self.unit_price = QDoubleSpinBox()
        self.unit_price.setMinimum(0)
        layout.addRow("Name *", self.name)
        layout.addRow("Category", self.category)
        layout.addRow("Quantity", self.quantity)
        layout.addRow("Min Stock Level", self.min_stock)
        layout.addRow("Unit Price", self.unit_price)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if self.data:
            self.name.setText(self.data.get('name', ''))
            self.category.setText(self.data.get('category', ''))
            self.quantity.setValue(self.data.get('quantity', 0))
            self.min_stock.setValue(self.data.get('min_stock_level', 5))
            self.unit_price.setValue(self.data.get('unit_price', 0))

    def get_data(self):
        return {
            'name': self.name.text().strip(),
            'category': self.category.text().strip(),
            'quantity': self.quantity.value(),
            'min_stock_level': self.min_stock.value(),
            'unit_price': self.unit_price.value()
        }


class SaleDialog(QDialog):
    """Dialog to record a merchandise sale."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Record Sale")
        self.setMinimumWidth(450)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        items = [i for i in get_all_inventory_items() if (i.get('quantity') or 0) > 0]
        self.item_combo = QComboBox()
        self.item_combo.addItem("-- Select Product --", None)
        self.item_data = {}
        for it in items:
            label = f"{it['name']} (₱{it.get('unit_price', 0):,.2f} each, {it.get('quantity', 0)} in stock)"
            self.item_combo.addItem(label, it['id'])
            self.item_data[it['id']] = it
        self.item_combo.currentIndexChanged.connect(self._on_item_changed)
        layout.addRow("Product *", self.item_combo)

        self.quantity = QSpinBox()
        self.quantity.setMinimum(1)
        self.quantity.setMaximum(9999)
        layout.addRow("Quantity *", self.quantity)

        self.unit_price = QDoubleSpinBox()
        self.unit_price.setMinimum(0)
        self.unit_price.setPrefix("₱ ")
        layout.addRow("Unit Price", self.unit_price)

        self.total_label = QLabel("Total: ₱0.00")
        self.total_label.setStyleSheet("color: #00d4aa; font-weight: bold;")
        layout.addRow("", self.total_label)
        self.quantity.valueChanged.connect(self._update_total)
        self.unit_price.valueChanged.connect(self._update_total)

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

    def _on_item_changed(self):
        item_id = self.item_combo.currentData()
        if item_id and item_id in self.item_data:
            it = self.item_data[item_id]
            self.quantity.setMaximum(it.get('quantity', 0))
            self.unit_price.setValue(it.get('unit_price', 0))

    def _update_total(self):
        qty = self.quantity.value()
        price = self.unit_price.value()
        self.total_label.setText(f"Total: ₱{qty * price:,.2f}")

    def get_data(self):
        return {
            'item_id': self.item_combo.currentData(),
            'quantity': self.quantity.value(),
            'unit_price': self.unit_price.value(),
            'method': self.method.currentText(),
            'notes': self.notes.text().strip()
        }


class InventoryPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Inventory")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.addTab(self.create_equipment_tab(), "Equipment")
        tabs.addTab(self.create_stock_tab(), "Supplements / Merchandise")
        tabs.addTab(self.create_sales_tab(), "Sales")
        layout.addWidget(tabs)

    def create_equipment_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        add_btn = QPushButton("Add Equipment")
        add_btn.clicked.connect(self.add_equipment)
        layout.addWidget(add_btn)
        self.equip_table = QTableWidget()
        self.equip_table.setColumnCount(5)
        self.equip_table.setHorizontalHeaderLabels(["Name", "Category", "Condition", "Qty", "Actions"])
        layout.addWidget(self.equip_table)
        return w

    def create_stock_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        btn_row = QHBoxLayout()
        add_btn = QPushButton("Add Item")
        add_btn.clicked.connect(self.add_inventory_item)
        sale_btn = QPushButton("Record Sale")
        sale_btn.setStyleSheet("background: #3498db;")
        sale_btn.clicked.connect(self.record_sale)
        btn_row.addWidget(add_btn)
        btn_row.addWidget(sale_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)
        low = get_low_stock_items()
        if low:
            alert = QLabel(f"⚠ {len(low)} item(s) below minimum stock level")
            alert.setStyleSheet("color: #e74c3c;")
            layout.addWidget(alert)
        self.stock_table = QTableWidget()
        self.stock_table.setColumnCount(5)
        self.stock_table.setHorizontalHeaderLabels(["Name", "Category", "Qty", "Min", "Actions"])
        layout.addWidget(self.stock_table)
        return w

    def create_sales_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        sale_btn = QPushButton("Record Sale")
        sale_btn.setStyleSheet("background: #3498db;")
        sale_btn.clicked.connect(self.record_sale)
        layout.addWidget(sale_btn)

        filter_row = QHBoxLayout()
        self.sales_start = QDateEdit()
        self.sales_start.setDate(QDate.currentDate().addMonths(-1))
        self.sales_end = QDateEdit()
        self.sales_end.setDate(QDate.currentDate())
        filter_row.addWidget(QLabel("From:"))
        filter_row.addWidget(self.sales_start)
        filter_row.addWidget(QLabel("To:"))
        filter_row.addWidget(self.sales_end)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_sales)
        filter_row.addWidget(refresh_btn)
        layout.addLayout(filter_row)

        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(7)
        self.sales_table.setHorizontalHeaderLabels(
            ["Date", "Product", "Qty", "Unit Price", "Total", "Payment", "Actions"]
        )
        self.sales_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.sales_table)
        return w

    def refresh(self):
        self.refresh_equipment()
        self.refresh_stock()
        if hasattr(self, 'sales_table'):
            self.refresh_sales()

    def refresh_equipment(self):
        items = get_all_equipment()
        self.equip_table.setRowCount(len(items))
        for i, e in enumerate(items):
            self.equip_table.setItem(i, 0, QTableWidgetItem(e.get('name', '')))
            self.equip_table.setItem(i, 1, QTableWidgetItem(e.get('category', '') or '-'))
            self.equip_table.setItem(i, 2, QTableWidgetItem(e.get('condition', '')))
            self.equip_table.setItem(i, 3, QTableWidgetItem(str(e.get('quantity', 0))))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 2, 2, 2)
            btn_layout.setSpacing(6)
            edit_btn = QPushButton("Edit")
            del_btn = QPushButton("Delete")
            # Ensure text is visible
            edit_btn.setMinimumWidth(70)
            del_btn.setMinimumWidth(70)
            del_btn.setStyleSheet("background: #e74c3c;")
            edit_btn.clicked.connect(lambda c, eid=e['id']: self.edit_equipment(eid))
            del_btn.clicked.connect(lambda c, eid=e['id'], name=e.get('name', ''): self.delete_equipment_record(eid, name))
            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(del_btn)
            self.equip_table.setCellWidget(i, 4, btn_widget)

    def refresh_stock(self):
        items = get_all_inventory_items()
        self.stock_table.setRowCount(len(items))
        for i, it in enumerate(items):
            self.stock_table.setItem(i, 0, QTableWidgetItem(it.get('name', '')))
            self.stock_table.setItem(i, 1, QTableWidgetItem(it.get('category', '') or '-'))
            qty = it.get('quantity', 0)
            min_q = it.get('min_stock_level', 0)
            low = " ⚠" if qty <= min_q else ""
            self.stock_table.setItem(i, 2, QTableWidgetItem(f"{qty}{low}"))
            self.stock_table.setItem(i, 3, QTableWidgetItem(str(min_q)))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 2, 2, 2)
            btn_layout.setSpacing(6)
            edit_btn = QPushButton("Edit")
            del_btn = QPushButton("Delete")
            edit_btn.setMinimumWidth(70)
            del_btn.setMinimumWidth(70)
            del_btn.setStyleSheet("background: #e74c3c;")
            edit_btn.clicked.connect(lambda c, iid=it['id']: self.edit_inventory_item(iid))
            del_btn.clicked.connect(lambda c, iid=it['id'], name=it.get('name', ''): self.delete_inventory_record(iid, name))
            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(del_btn)
            self.stock_table.setCellWidget(i, 4, btn_widget)

    def add_equipment(self):
        dlg = EquipmentFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['name']:
                QMessageBox.warning(self, "Error", "Name required.")
                return
            add_equipment(d)
            QMessageBox.information(self, "Success", "Equipment added.")
            self.refresh()

    def edit_equipment(self, eid):
        from database.db import execute_query
        e = execute_query("SELECT * FROM equipment WHERE id = ?", (eid,), fetch_one=True)
        if not e:
            return
        dlg = EquipmentFormDialog(self, dict(e))
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['name']:
                QMessageBox.warning(self, "Error", "Name required.")
                return
            update_equipment(eid, d)
            QMessageBox.information(self, "Success", "Equipment updated.")
            self.refresh()

    def delete_equipment_record(self, equip_id: int, name: str):
        reply = QMessageBox.question(
            self, "Delete Equipment",
            f"Permanently delete '{name}'?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            delete_equipment(equip_id)
            QMessageBox.information(self, "Deleted", "Equipment deleted.")
            self.refresh()

    def add_inventory_item(self):
        dlg = InventoryFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['name']:
                QMessageBox.warning(self, "Error", "Name required.")
                return
            add_inventory_item(d)
            QMessageBox.information(self, "Success", "Item added.")
            self.refresh()

    def edit_inventory_item(self, iid):
        from database.db import execute_query
        it = execute_query("SELECT * FROM inventory_items WHERE id = ?", (iid,), fetch_one=True)
        if not it:
            return
        dlg = InventoryFormDialog(self, dict(it))
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['name']:
                QMessageBox.warning(self, "Error", "Name required.")
                return
            from database.db import get_connection
            conn = get_connection()
            conn.execute(
                "UPDATE inventory_items SET name=?, category=?, quantity=?, min_stock_level=?, unit_price=? WHERE id=?",
                (d['name'], d['category'], d['quantity'], d['min_stock_level'], d['unit_price'], iid)
            )
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Success", "Item updated.")
            self.refresh()

    def delete_inventory_record(self, item_id: int, name: str):
        reply = QMessageBox.question(
            self, "Delete Item",
            f"Permanently delete '{name}'?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            ok = delete_inventory_item(item_id)
            if not ok:
                QMessageBox.warning(
                    self,
                    "Cannot Delete",
                    "This item has sales history and cannot be deleted.\n"
                    "Delete related sales first if you really need to remove it."
                )
            else:
                QMessageBox.information(self, "Deleted", "Item deleted.")
            self.refresh()

    def record_sale(self):
        items = [i for i in get_all_inventory_items() if (i.get('quantity') or 0) > 0]
        if not items:
            QMessageBox.warning(self, "No Stock", "No products in stock to sell.")
            return
        dlg = SaleDialog(self)
        if dlg.exec_() != QDialog.Accepted:
            return
        d = dlg.get_data()
        if not d['item_id']:
            QMessageBox.warning(self, "Error", "Select a product.")
            return
        sale_id = record_sale(
            d['item_id'], d['quantity'],
            unit_price=d['unit_price'], payment_method=d['method'],
            notes=d['notes'], sold_by=self.user.get('id')
        )
        if sale_id:
            total = d['quantity'] * d['unit_price']
            QMessageBox.information(
                self, "Success",
                f"Sale recorded. Total: ₱{total:,.2f}"
            )
            self.refresh()
        else:
            QMessageBox.warning(self, "Error", "Failed to record sale. Check stock quantity.")

    def refresh_sales(self):
        if not hasattr(self, 'sales_table'):
            return
        start = self.sales_start.date().toString("yyyy-MM-dd")
        end = self.sales_end.date().toString("yyyy-MM-dd")
        sales = get_sales_logs(start_date=start, end_date=end, limit=200)
        self.sales_table.setRowCount(len(sales))
        for i, s in enumerate(sales):
            self.sales_table.setItem(i, 0, QTableWidgetItem(str(s.get('sale_date', ''))[:19]))
            self.sales_table.setItem(i, 1, QTableWidgetItem(s.get('item_name', '')))
            self.sales_table.setItem(i, 2, QTableWidgetItem(str(s.get('quantity', 0))))
            self.sales_table.setItem(i, 3, QTableWidgetItem(f"₱{s.get('unit_price', 0):,.2f}"))
            self.sales_table.setItem(i, 4, QTableWidgetItem(f"₱{s.get('total_amount', 0):,.2f}"))
            self.sales_table.setItem(i, 5, QTableWidgetItem(s.get('payment_method', '')))

            # Actions (delete) column
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(2, 2, 2, 2)
            actions_layout.setSpacing(6)
            del_btn = QPushButton("Delete")
            del_btn.setMinimumWidth(70)
            del_btn.setStyleSheet("background: #e74c3c;")
            del_btn.clicked.connect(
                lambda c, sid=s["id"], name=s.get("item_name", ""), qty=s.get("quantity", 0): 
                    self.delete_sale_record(sid, name, qty)
            )
            actions_layout.addWidget(del_btn)
            actions_layout.addStretch()
            self.sales_table.setCellWidget(i, 6, actions_widget)

    def delete_sale_record(self, sale_id: int, item_name: str, qty: int):
        reply = QMessageBox.question(
            self,
            "Delete Sale",
            f"Delete sale of {qty} x '{item_name}' and restore stock?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            ok = delete_sale(sale_id)
            if ok:
                QMessageBox.information(self, "Deleted", "Sale deleted and stock restored.")
            else:
                QMessageBox.warning(self, "Error", "Sale could not be deleted (it may already be gone).")
            self.refresh()
