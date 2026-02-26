"""
Membership Plans Model
"""
from database.db import execute_query, execute_update


def get_all_plans(active_only=True):
    """Get all membership plans."""
    if active_only:
        return execute_query("SELECT * FROM membership_plans WHERE is_active = 1 ORDER BY duration_months")
    return execute_query("SELECT * FROM membership_plans ORDER BY duration_months")


def get_plan(plan_id: int):
    """Get plan by id."""
    return execute_query("SELECT * FROM membership_plans WHERE id = ?", (plan_id,), fetch_one=True)


def create_plan(name: str, duration_months: int, price: float, description: str = ""):
    """Create new membership plan."""
    return execute_update(
        "INSERT INTO membership_plans (name, duration_months, price, description) VALUES (?, ?, ?, ?)",
        (name, duration_months, price, description)
    )


def update_plan(plan_id: int, name: str, duration_months: int, price: float, description: str = "", is_active: int = 1):
    """Update membership plan."""
    execute_update(
        "UPDATE membership_plans SET name=?, duration_months=?, price=?, description=?, is_active=? WHERE id=?",
        (name, duration_months, price, description, is_active, plan_id)
    )


def assign_membership(member_id: int, plan_id: int, start_date: str, end_date: str):
    """Assign membership plan to member."""
    return execute_update(
        "INSERT INTO member_memberships (member_id, plan_id, start_date, end_date) VALUES (?, ?, ?, ?)",
        (member_id, plan_id, start_date, end_date)
    )


def get_member_active_membership(member_id: int):
    """Get member's active membership."""
    return execute_query(
        """SELECT mm.*, mp.name as plan_name, mp.duration_months, mp.price 
           FROM member_memberships mm 
           JOIN membership_plans mp ON mm.plan_id = mp.id 
           WHERE mm.member_id = ? AND mm.status = 'active' 
           ORDER BY mm.end_date DESC LIMIT 1""",
        (member_id,),
        fetch_one=True
    )


def get_member_memberships(member_id: int):
    """Get all memberships for a member."""
    return execute_query(
        """SELECT mm.*, mp.name as plan_name, mp.duration_months, mp.price 
           FROM member_memberships mm 
           JOIN membership_plans mp ON mm.plan_id = mp.id 
           WHERE mm.member_id = ? ORDER BY mm.start_date DESC""",
        (member_id,)
    )
