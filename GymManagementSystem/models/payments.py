"""
Payment and Billing Model
"""
from database.db import execute_query, execute_update, get_connection
from utils.security import generate_receipt_number
from datetime import datetime


def record_payment(member_id: int, amount: float, payment_method: str, 
                   discount_amount: float = 0, reference_number: str = "",
                   membership_id: int = None, notes: str = "", received_by: int = None):
    """Record a payment. Returns payment id."""
    final_amount = amount - discount_amount
    receipt_number = generate_receipt_number()
    return execute_update(
        """INSERT INTO payments (member_id, membership_id, amount, discount_amount, final_amount,
           payment_method, reference_number, receipt_number, notes, received_by) 
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (member_id, membership_id, amount, discount_amount, final_amount,
         payment_method, reference_number, receipt_number, notes, received_by)
    )


def get_member_payments(member_id: int, limit=50):
    """Get payment history for member."""
    return execute_query(
        """SELECT p.*, m.first_name, m.last_name, m.member_id as mem_id 
           FROM payments p 
           JOIN members m ON p.member_id = m.id 
           WHERE p.member_id = ? 
           ORDER BY p.payment_date DESC LIMIT ?""",
        (member_id, limit)
    )


def get_revenue_today():
    """Get today's total revenue."""
    result = execute_query(
        "SELECT COALESCE(SUM(final_amount), 0) as total FROM payments WHERE date(payment_date) = date('now')",
        fetch_one=True
    )
    return result['total'] if result else 0


def get_revenue_month():
    """Get current month revenue."""
    result = execute_query(
        "SELECT COALESCE(SUM(final_amount), 0) as total FROM payments WHERE strftime('%Y-%m', payment_date) = strftime('%Y-%m', 'now')",
        fetch_one=True
    )
    return result['total'] if result else 0


def get_revenue_daily(start_date: str, end_date: str):
    """Get daily revenue for date range."""
    return execute_query(
        """SELECT date(payment_date) as day, SUM(final_amount) as total 
           FROM payments 
           WHERE date(payment_date) BETWEEN ? AND ? 
           GROUP BY date(payment_date) ORDER BY day""",
        (start_date, end_date)
    )
