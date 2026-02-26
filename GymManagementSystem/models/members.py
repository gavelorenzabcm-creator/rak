"""
Member Management Model
"""
from database.db import execute_query, execute_update, get_connection
from config import MEMBER_ID_PREFIX, MEMBER_ID_PADDING
import os
from datetime import date


def generate_member_id():
    """Generate next member ID."""
    result = execute_query(
        "SELECT member_id FROM members ORDER BY id DESC LIMIT 1"
    )
    if result and result[0].get('member_id'):
        try:
            num = int(result[0]['member_id'].replace(MEMBER_ID_PREFIX, ""))
            next_num = num + 1
        except (ValueError, KeyError):
            next_num = 1
    else:
        next_num = 1
    return f"{MEMBER_ID_PREFIX}{str(next_num).zfill(MEMBER_ID_PADDING)}"


def add_member(data: dict) -> int:
    """Add new member. Returns member id."""
    member_id = generate_member_id()
    gender_val = data.get('gender', '') or None
    return execute_update(
        """INSERT INTO members (
           member_id, first_name, last_name, email, phone, address,
           gender, emergency_contact, emergency_phone, photo_path,
           date_of_birth, join_date, registration_fee, registration_expiry, notes
           ) 
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, date('now'), ?, ?, ?)""",
        (
            member_id,
            data.get('first_name', ''),
            data.get('last_name', ''),
            data.get('email', ''),
            data.get('phone', ''),
            data.get('address', ''),
            gender_val,
            data.get('emergency_contact', ''),
            data.get('emergency_phone', ''),
            data.get('photo_path', ''),
            data.get('date_of_birth', ''),
            data.get('registration_fee', 0),
            data.get('registration_expiry', ''),
            data.get('notes', '')
        )
    )


def update_member(member_db_id: int, data: dict):
    """Update member record."""
    conn = get_connection()
    try:
        gender_val = data.get('gender', '') or None
        conn.execute(
            """UPDATE members SET first_name=?, last_name=?, email=?, phone=?, address=?,
               gender=?, emergency_contact=?, emergency_phone=?, photo_path=?, 
               date_of_birth=?, registration_fee=?, registration_expiry=?, notes=?, 
               updated_at=CURRENT_TIMESTAMP WHERE id=?""",
            (
                data.get('first_name', ''),
                data.get('last_name', ''),
                data.get('email', ''),
                data.get('phone', ''),
                data.get('address', ''),
                gender_val,
                data.get('emergency_contact', ''),
                data.get('emergency_phone', ''),
                data.get('photo_path', ''),
                data.get('date_of_birth', ''),
                data.get('registration_fee', 0),
                data.get('registration_expiry', ''),
                data.get('notes', ''),
                member_db_id
            )
        )
        conn.commit()
    finally:
        conn.close()


def delete_member(member_db_id: int):
    """Permanently delete a member and related data.

    Removes memberships, attendance, payments, trainer links, class registrations,
    and training sessions referencing this member before deleting the member row.
    """
    conn = get_connection()
    try:
        # Delete payments linked to this member's memberships first (FK on membership_id)
        conn.execute(
            """DELETE FROM payments 
               WHERE membership_id IN (
                   SELECT id FROM member_memberships WHERE member_id = ?
               )""",
            (member_db_id,),
        )
        # Delete payments directly linked to this member
        conn.execute("DELETE FROM payments WHERE member_id = ?", (member_db_id,))
        # Delete dependent records to satisfy foreign key constraints
        conn.execute("DELETE FROM member_memberships WHERE member_id = ?", (member_db_id,))
        conn.execute("DELETE FROM attendance WHERE member_id = ?", (member_db_id,))
        conn.execute("DELETE FROM member_trainers WHERE member_id = ?", (member_db_id,))
        conn.execute("DELETE FROM training_sessions WHERE member_id = ?", (member_db_id,))
        conn.execute("DELETE FROM class_registrations WHERE member_id = ?", (member_db_id,))
        # Finally delete the member
        conn.execute("DELETE FROM members WHERE id = ?", (member_db_id,))
        conn.commit()
    finally:
        conn.close()


def get_member_by_id(member_db_id: int):
    """Get member by database id."""
    return execute_query(
        "SELECT * FROM members WHERE id = ?",
        (member_db_id,),
        fetch_one=True
    )


def get_member_by_member_id(member_id: str):
    """Get member by member_id (e.g. MEM000001)."""
    return execute_query(
        "SELECT * FROM members WHERE member_id = ?",
        (member_id,),
        fetch_one=True
    )


def get_members(status=None, search="", limit=50, offset=0):
    """Get members with optional filter and pagination."""
    query = "SELECT * FROM members WHERE 1=1"
    params = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if search:
        query += " AND (first_name LIKE ? OR last_name LIKE ? OR member_id LIKE ? OR phone LIKE ?)"
        search_term = f"%{search}%"
        params.extend([search_term, search_term, search_term, search_term])
    query += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    return execute_query(query, tuple(params))


def get_members_count(status=None, search=""):
    """Get total member count with filters."""
    query = "SELECT COUNT(*) as count FROM members WHERE 1=1"
    params = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if search:
        query += " AND (first_name LIKE ? OR last_name LIKE ? OR member_id LIKE ?)"
        search_term = f"%{search}%"
        params.extend([search_term, search_term, search_term])
    result = execute_query(query, tuple(params), fetch_one=True)
    return result['count'] if result else 0


def freeze_member(member_db_id: int, until_date: date):
    """Freeze member membership until date."""
    execute_update(
        "UPDATE members SET is_frozen=1, frozen_until=?, status='frozen', updated_at=CURRENT_TIMESTAMP WHERE id=?",
        (until_date.isoformat(), member_db_id)
    )


def unfreeze_member(member_db_id: int):
    """Unfreeze member."""
    execute_update(
        "UPDATE members SET is_frozen=0, frozen_until=NULL, status='active', updated_at=CURRENT_TIMESTAMP WHERE id=?",
        (member_db_id,)
    )


def update_membership_expiry():
    """Update expired memberships - run periodically."""
    conn = get_connection()
    try:
        conn.execute(
            """UPDATE members SET status='expired' WHERE id IN 
               (SELECT m.id FROM members m JOIN member_memberships mm ON m.id=mm.member_id 
                WHERE mm.end_date < date('now') AND mm.status='active')"""
        )
        conn.execute(
            "UPDATE member_memberships SET status='expired' WHERE end_date < date('now') AND status='active'"
        )
        conn.commit()
    finally:
        conn.close()
