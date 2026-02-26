"""
Authentication and User Management
"""
from database.db import get_connection, execute_query, execute_update
from utils.security import hash_password, verify_password


def authenticate(username: str, password: str):
    """Authenticate user and return user dict or None."""
    result = execute_query(
        "SELECT * FROM users WHERE username = ? AND is_active = 1",
        (username,),
        fetch_one=True
    )
    if not result:
        return None
    if not verify_password(password, result['password_hash']):
        return None
    return dict(result)


def log_activity(user_id: int, action: str, details: str = ""):
    """Log user activity."""
    execute_update(
        "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
        (user_id, action, details)
    )


def get_users():
    """Get all users (passwords excluded)."""
    rows = execute_query(
        "SELECT id, username, role, full_name, email, is_active, created_at FROM users"
    )
    return rows


def create_user(username: str, password: str, role: str, full_name: str, email: str = ""):
    """Create new user."""
    pwd_hash = hash_password(password)
    return execute_update(
        "INSERT INTO users (username, password_hash, role, full_name, email) VALUES (?, ?, ?, ?, ?)",
        (username, pwd_hash, role, full_name, email)
    )


def update_user(user_id: int, role: str = None, full_name: str = None, email: str = None, is_active: int = None):
    """Update user details."""
    conn = get_connection()
    try:
        updates = []
        params = []
        if role is not None:
            updates.append("role = ?")
            params.append(role)
        if full_name is not None:
            updates.append("full_name = ?")
            params.append(full_name)
        if email is not None:
            updates.append("email = ?")
            params.append(email)
        if is_active is not None:
            updates.append("is_active = ?")
            params.append(is_active)
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(user_id)
        conn.execute(
            f"UPDATE users SET {', '.join(updates)} WHERE id = ?",
            params
        )
        conn.commit()
    finally:
        conn.close()


def change_password(user_id: int, new_password: str):
    """Change user password."""
    pwd_hash = hash_password(new_password)
    execute_update(
        "UPDATE users SET password_hash = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (pwd_hash, user_id)
    )


def get_activity_logs(limit=100):
    """Get recent activity logs."""
    return execute_query(
        """SELECT al.*, u.username FROM activity_logs al 
           LEFT JOIN users u ON al.user_id = u.id 
           ORDER BY al.timestamp DESC LIMIT ?""",
        (limit,)
    )
