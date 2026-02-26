"""
Walk-in Model - Daily/single-visit customers
"""
from database.db import execute_query, execute_update
from utils.security import generate_receipt_number
from datetime import datetime


def create_walkin(visitor_name: str, amount: float, payment_method: str,
                  phone: str = "", reference_number: str = "", notes: str = "",
                  received_by: int = None) -> int:
    """Create a walk-in visit with payment and check-in. Returns walk_in id."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    receipt_number = generate_receipt_number()
    return execute_update(
        """INSERT INTO walk_ins (visitor_name, phone, amount, payment_method,
           receipt_number, check_in, notes, received_by)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (visitor_name.strip(), phone.strip() or None, amount, payment_method,
         receipt_number, now, notes.strip() or None, received_by)
    )


def checkout_walkin(walkin_id: int):
    """Record walk-in check-out."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    execute_update(
        "UPDATE walk_ins SET check_out = ? WHERE id = ?",
        (now, walkin_id)
    )


def delete_walkin(walkin_id: int) -> bool:
    """Delete a walk-in record. Returns True if deleted."""
    execute_update("DELETE FROM walk_ins WHERE id = ?", (walkin_id,))
    return True


def get_open_walkin(visitor_name: str = None) -> dict:
    """Get walk-in with no check-out. If visitor_name given, match by name."""
    if visitor_name:
        name = visitor_name.strip()
        return execute_query(
            """SELECT * FROM walk_ins WHERE check_out IS NULL
               AND LOWER(visitor_name) LIKE LOWER(?) ORDER BY check_in DESC LIMIT 1""",
            (f"%{name}%",),
            fetch_one=True
        )
    return None


def get_open_walkin_by_id(walkin_id: int) -> dict:
    """Get walk-in by id if still checked in."""
    return execute_query(
        "SELECT * FROM walk_ins WHERE id = ? AND check_out IS NULL",
        (walkin_id,),
        fetch_one=True
    )


def get_walkin_logs(start_date: str = None, end_date: str = None, limit: int = 200):
    """Get walk-in logs with optional date filters."""
    query = "SELECT * FROM walk_ins WHERE 1=1"
    params = []
    if start_date:
        query += " AND date(check_in) >= ?"
        params.append(start_date)
    if end_date:
        query += " AND date(check_in) <= ?"
        params.append(end_date)
    query += " ORDER BY check_in DESC LIMIT ?"
    params.append(limit)
    return execute_query(query, tuple(params))


def get_today_walkin_count() -> int:
    """Get count of walk-in check-ins today."""
    result = execute_query(
        "SELECT COUNT(*) as count FROM walk_ins WHERE date(check_in) = date('now')",
        fetch_one=True
    )
    return result['count'] if result else 0


def get_walkin_revenue_today() -> float:
    """Get today's walk-in revenue."""
    result = execute_query(
        "SELECT COALESCE(SUM(amount), 0) as total FROM walk_ins WHERE date(check_in) = date('now')",
        fetch_one=True
    )
    return result['total'] if result else 0


def get_walkin_revenue_month() -> float:
    """Get current month walk-in revenue."""
    result = execute_query(
        """SELECT COALESCE(SUM(amount), 0) as total FROM walk_ins
           WHERE strftime('%Y-%m', check_in) = strftime('%Y-%m', 'now')""",
        fetch_one=True
    )
    return result['total'] if result else 0
