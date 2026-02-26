"""
Attendance Model
"""
from database.db import execute_query, execute_update
from datetime import datetime, date


def check_in(member_id: int, scan_type: str = 'manual', notes: str = ""):
    """Record check-in. Returns attendance id."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return execute_update(
        "INSERT INTO attendance (member_id, check_in, scan_type, notes) VALUES (?, ?, ?, ?)",
        (member_id, now, scan_type, notes)
    )


def check_out(attendance_id: int):
    """Record check-out."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    execute_update(
        "UPDATE attendance SET check_out = ? WHERE id = ?",
        (now, attendance_id)
    )


def get_today_attendance_count():
    """Get count of check-ins today."""
    result = execute_query(
        "SELECT COUNT(*) as count FROM attendance WHERE date(check_in) = date('now')",
        fetch_one=True
    )
    return result['count'] if result else 0


def get_attendance_logs(member_id: int = None, start_date: str = None, end_date: str = None, limit=100):
    """Get attendance logs with filters."""
    query = """SELECT a.*, m.first_name, m.last_name, m.member_id as mem_id 
               FROM attendance a 
               JOIN members m ON a.member_id = m.id WHERE 1=1"""
    params = []
    if member_id:
        query += " AND a.member_id = ?"
        params.append(member_id)
    if start_date:
        query += " AND date(a.check_in) >= ?"
        params.append(start_date)
    if end_date:
        query += " AND date(a.check_in) <= ?"
        params.append(end_date)
    query += " ORDER BY a.check_in DESC LIMIT ?"
    params.append(limit)
    return execute_query(query, tuple(params))


def get_open_checkin(member_id: int):
    """Get attendance record with no check-out (member still in gym)."""
    return execute_query(
        "SELECT * FROM attendance WHERE member_id = ? AND check_out IS NULL ORDER BY check_in DESC LIMIT 1",
        (member_id,),
        fetch_one=True
    )
