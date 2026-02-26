"""
Inventory and Equipment Model
"""
from database.db import execute_query, execute_update


def get_all_equipment():
    """Get all equipment."""
    return execute_query("SELECT * FROM equipment ORDER BY name")


def add_equipment(data: dict) -> int:
    """Add equipment."""
    return execute_update(
        """INSERT INTO equipment (name, category, condition, purchase_date, last_maintenance_date, 
           next_maintenance_date, quantity, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (data.get('name', ''), data.get('category', ''), data.get('condition', 'good'),
         data.get('purchase_date', ''), data.get('last_maintenance_date', ''),
         data.get('next_maintenance_date', ''), data.get('quantity', 1), data.get('notes', ''))
    )


def update_equipment(equip_id: int, data: dict):
    """Update equipment."""
    execute_update(
        """UPDATE equipment SET name=?, category=?, condition=?, purchase_date=?, 
           last_maintenance_date=?, next_maintenance_date=?, quantity=?, notes=? WHERE id=?""",
        (data.get('name', ''), data.get('category', ''), data.get('condition', 'good'),
         data.get('purchase_date', ''), data.get('last_maintenance_date', ''),
         data.get('next_maintenance_date', ''), data.get('quantity', 1), data.get('notes', ''),
         equip_id)
    )


def delete_equipment(equip_id: int) -> bool:
    """Delete equipment record."""
    execute_update("DELETE FROM equipment WHERE id = ?", (equip_id,))
    return True


def get_low_stock_equipment():
    """Get equipment needing maintenance."""
    return execute_query(
        "SELECT * FROM equipment WHERE condition = 'maintenance' OR condition = 'poor'"
    )


def get_all_inventory_items():
    """Get all inventory items (supplements/merchandise)."""
    return execute_query("SELECT * FROM inventory_items ORDER BY name")


def get_low_stock_items():
    """Get items below min stock level."""
    return execute_query(
        "SELECT * FROM inventory_items WHERE quantity <= min_stock_level"
    )


def add_inventory_item(data: dict) -> int:
    """Add inventory item."""
    return execute_update(
        """INSERT INTO inventory_items (name, category, quantity, min_stock_level, unit_price, supplier, notes) 
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (data.get('name', ''), data.get('category', ''), data.get('quantity', 0),
         data.get('min_stock_level', 5), data.get('unit_price', 0), data.get('supplier', ''),
         data.get('notes', ''))
    )


def update_inventory_quantity(item_id: int, quantity: int):
    """Update inventory quantity."""
    execute_update(
        "UPDATE inventory_items SET quantity = ?, last_restocked = date('now') WHERE id = ?",
        (quantity, item_id)
    )


def delete_inventory_item(item_id: int) -> bool:
    """Delete inventory item.

    If the item has sales history, prevent deletion to avoid breaking references.
    Returns True on success, False if blocked.
    """
    sale_check = execute_query(
        "SELECT COUNT(*) as cnt FROM merchandise_sales WHERE item_id = ?",
        (item_id,),
        fetch_one=True,
    )
    if sale_check and sale_check.get("cnt", 0) > 0:
        return False
    execute_update("DELETE FROM inventory_items WHERE id = ?", (item_id,))
    return True


def record_sale(item_id: int, quantity: int, unit_price: float = None,
                payment_method: str = 'cash', notes: str = "", sold_by: int = None) -> int:
    """Record merchandise sale. Deducts from stock. Returns sale id or 0 on failure."""
    item = execute_query("SELECT * FROM inventory_items WHERE id = ?", (item_id,), fetch_one=True)
    if not item:
        return 0
    avail = item.get('quantity', 0)
    if quantity <= 0 or quantity > avail:
        return 0
    price = unit_price if unit_price is not None else item.get('unit_price', 0)
    total = quantity * price
    sale_id = execute_update(
        """INSERT INTO merchandise_sales (item_id, quantity, unit_price, total_amount,
           payment_method, notes, sold_by) VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (item_id, quantity, price, total, payment_method, notes or None, sold_by)
    )
    new_qty = avail - quantity
    execute_update("UPDATE inventory_items SET quantity = ? WHERE id = ?", (new_qty, item_id))
    return sale_id


def get_sales_logs(start_date: str = None, end_date: str = None, limit: int = 100):
    """Get merchandise sales with item details."""
    query = """SELECT s.*, i.name as item_name, i.category
               FROM merchandise_sales s
               JOIN inventory_items i ON s.item_id = i.id WHERE 1=1"""
    params = []
    if start_date:
        query += " AND date(s.sale_date) >= ?"
        params.append(start_date)
    if end_date:
        query += " AND date(s.sale_date) <= ?"
        params.append(end_date)
    query += " ORDER BY s.sale_date DESC LIMIT ?"
    params.append(limit)
    return execute_query(query, tuple(params))


def delete_sale(sale_id: int) -> bool:
    """Delete a merchandise sale and restore stock quantity.

    Returns True if deleted, False if sale not found.
    """
    sale = execute_query(
        "SELECT id, item_id, quantity FROM merchandise_sales WHERE id = ?",
        (sale_id,),
        fetch_one=True,
    )
    if not sale:
        return False
    item_id = sale.get("item_id")
    qty = sale.get("quantity", 0)
    # Delete the sale
    execute_update("DELETE FROM merchandise_sales WHERE id = ?", (sale_id,))
    # Restore stock
    item = execute_query(
        "SELECT quantity FROM inventory_items WHERE id = ?",
        (item_id,),
        fetch_one=True,
    )
    if item is not None:
        new_qty = (item.get("quantity", 0) or 0) + (qty or 0)
        execute_update(
            "UPDATE inventory_items SET quantity = ? WHERE id = ?",
            (new_qty, item_id),
        )
    return True


def get_merchandise_revenue_today() -> float:
    """Get today's merchandise sales total."""
    result = execute_query(
        "SELECT COALESCE(SUM(total_amount), 0) as total FROM merchandise_sales WHERE date(sale_date) = date('now')",
        fetch_one=True
    )
    return result['total'] if result else 0


def get_merchandise_revenue_month() -> float:
    """Get current month merchandise sales total."""
    result = execute_query(
        """SELECT COALESCE(SUM(total_amount), 0) as total FROM merchandise_sales
           WHERE strftime('%Y-%m', sale_date) = strftime('%Y-%m', 'now')""",
        fetch_one=True
    )
    return result['total'] if result else 0
