"""
Receipt PDF Generation
"""
import os
from datetime import datetime

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import inch
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import execute_query
from config import DATA_DIR


def generate_receipt_pdf(payment_id: int) -> str:
    """Generate PDF receipt for payment. Returns file path."""
    if not HAS_REPORTLAB:
        return None
    payment = execute_query(
        """SELECT p.*, m.first_name, m.last_name, m.member_id, m.phone 
           FROM payments p JOIN members m ON p.member_id = m.id 
           WHERE p.id = ?""",
        (payment_id,),
        fetch_one=True
    )
    if not payment:
        return None
    os.makedirs(os.path.join(DATA_DIR, 'receipts'), exist_ok=True)
    filename = f"receipt_{payment.get('receipt_number', payment_id)}.pdf"
    filepath = os.path.join(DATA_DIR, 'receipts', filename)
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    y = height - inch
    c.setFont("Helvetica-Bold", 18)
    c.drawString(inch, y, "RAK FitManage - Payment Receipt")
    y -= 30
    c.setFont("Helvetica", 12)
    c.drawString(inch, y, f"Receipt #: {payment.get('receipt_number', '')}")
    y -= 20
    c.drawString(inch, y, f"Date: {str(payment.get('payment_date', ''))[:19]}")
    y -= 20
    c.drawString(inch, y, f"Member: {payment.get('first_name', '')} {payment.get('last_name', '')}")
    y -= 20
    c.drawString(inch, y, f"Member ID: {payment.get('member_id', '')}")
    y -= 30
    c.drawString(inch, y, f"Amount:       P {payment.get('amount', 0):,.2f}")
    y -= 20
    c.drawString(inch, y, f"Discount:     P {payment.get('discount_amount', 0):,.2f}")
    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(inch, y, f"Total Paid:   P {payment.get('final_amount', 0):,.2f}")
    y -= 20
    c.setFont("Helvetica", 12)
    c.drawString(inch, y, f"Payment Method: {payment.get('payment_method', '').upper()}")
    if payment.get('reference_number'):
        y -= 20
        c.drawString(inch, y, f"Reference: {payment.get('reference_number', '')}")
    y -= 50
    c.setFont("Helvetica", 10)
    c.drawString(inch, y, "Thank you for your payment!")
    c.save()
    return filepath


def generate_walkin_receipt_pdf(walkin_id: int) -> str:
    """Generate PDF receipt for walk-in. Returns file path."""
    if not HAS_REPORTLAB:
        return None
    walkin = execute_query(
        "SELECT * FROM walk_ins WHERE id = ?", (walkin_id,), fetch_one=True
    )
    if not walkin:
        return None
    os.makedirs(os.path.join(DATA_DIR, 'receipts'), exist_ok=True)
    filename = f"walkin_receipt_{walkin.get('receipt_number', walkin_id)}.pdf"
    filepath = os.path.join(DATA_DIR, 'receipts', filename)
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    y = height - inch
    c.setFont("Helvetica-Bold", 18)
    c.drawString(inch, y, "RAK FitManage - Walk-In Receipt")
    y -= 30
    c.setFont("Helvetica", 12)
    c.drawString(inch, y, f"Receipt #: {walkin.get('receipt_number', '')}")
    y -= 20
    c.drawString(inch, y, f"Date: {str(walkin.get('check_in', ''))[:19]}")
    y -= 20
    c.drawString(inch, y, f"Visitor: {walkin.get('visitor_name', '')}")
    if walkin.get('phone'):
        y -= 20
        c.drawString(inch, y, f"Phone: {walkin.get('phone', '')}")
    y -= 30
    c.setFont("Helvetica-Bold", 12)
    c.drawString(inch, y, f"Amount Paid: P {walkin.get('amount', 0):,.2f}")
    y -= 20
    c.setFont("Helvetica", 12)
    c.drawString(inch, y, f"Payment Method: {walkin.get('payment_method', '').upper()}")
    y -= 50
    c.setFont("Helvetica", 10)
    c.drawString(inch, y, "Thank you for visiting!")
    c.save()
    return filepath
