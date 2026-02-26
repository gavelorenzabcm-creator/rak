"""
Trainer Management Model
"""
from database.db import execute_query, execute_update


def get_all_trainers(active_only=True):
    """Get all trainers."""
    if active_only:
        return execute_query("SELECT * FROM trainers WHERE is_active = 1 ORDER BY last_name")
    return execute_query("SELECT * FROM trainers ORDER BY last_name")


def get_trainer(trainer_id: int):
    """Get trainer by id."""
    return execute_query("SELECT * FROM trainers WHERE id = ?", (trainer_id,), fetch_one=True)


def add_trainer(data: dict) -> int:
    """Add new trainer."""
    return execute_update(
        """INSERT INTO trainers (first_name, last_name, email, phone, specialization, hire_date) 
           VALUES (?, ?, ?, ?, ?, ?)""",
        (data.get('first_name', ''), data.get('last_name', ''), data.get('email', ''),
         data.get('phone', ''), data.get('specialization', ''), data.get('hire_date', ''))
    )


def update_trainer(trainer_id: int, data: dict):
    """Update trainer."""
    execute_update(
        """UPDATE trainers SET first_name=?, last_name=?, email=?, phone=?, 
           specialization=?, hire_date=?, is_active=? WHERE id=?""",
        (data.get('first_name', ''), data.get('last_name', ''), data.get('email', ''),
         data.get('phone', ''), data.get('specialization', ''), data.get('hire_date', ''),
         data.get('is_active', 1), trainer_id)
    )


def assign_member_to_trainer(member_id: int, trainer_id: int, notes: str = ""):
    """Assign member to trainer."""
    try:
        return execute_update(
            "INSERT INTO member_trainers (member_id, trainer_id, notes) VALUES (?, ?, ?)",
            (member_id, trainer_id, notes)
        )
    except:
        return None  # Already assigned


def get_trainer_members(trainer_id: int):
    """Get members assigned to trainer."""
    return execute_query(
        """SELECT m.*, mt.assigned_date, mt.notes 
           FROM members m 
           JOIN member_trainers mt ON m.id = mt.member_id 
           WHERE mt.trainer_id = ? AND m.status = 'active'""",
        (trainer_id,)
    )


def log_training_session(member_id: int, trainer_id: int, session_date: str, 
                         start_time: str = "", end_time: str = "", notes: str = ""):
    """Log a training session."""
    return execute_update(
        "INSERT INTO training_sessions (member_id, trainer_id, session_date, start_time, end_time, notes) VALUES (?, ?, ?, ?, ?, ?)",
        (member_id, trainer_id, session_date, start_time, end_time, notes)
    )
