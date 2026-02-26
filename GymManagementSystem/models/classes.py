"""
Class Scheduling Model
"""
from database.db import execute_query, execute_update


def get_all_classes(active_only=True):
    """Get all group classes."""
    if active_only:
        return execute_query(
            """SELECT gc.*, t.first_name || ' ' || t.last_name as trainer_name 
               FROM group_classes gc LEFT JOIN trainers t ON gc.trainer_id = t.id 
               WHERE gc.is_active = 1 ORDER BY gc.schedule_day, gc.start_time"""
        )
    return execute_query(
        """SELECT gc.*, t.first_name || ' ' || t.last_name as trainer_name 
           FROM group_classes gc LEFT JOIN trainers t ON gc.trainer_id = t.id 
           ORDER BY gc.schedule_day, gc.start_time"""
    )


def create_class(name: str, description: str, trainer_id: int, schedule_day: str,
                 start_time: str, end_time: str, capacity: int):
    """Create group class."""
    return execute_update(
        """INSERT INTO group_classes (name, description, trainer_id, schedule_day, start_time, end_time, capacity) 
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (name, description, trainer_id, schedule_day, start_time, end_time, capacity)
    )


def register_member_to_class(class_id: int, member_id: int):
    """Register member for class."""
    try:
        return execute_update(
            "INSERT INTO class_registrations (class_id, member_id) VALUES (?, ?)",
            (class_id, member_id)
        )
    except:
        return None  # Already registered


def get_class_registrations(class_id: int):
    """Get members registered for class."""
    return execute_query(
        """SELECT m.*, cr.registration_date FROM members m 
           JOIN class_registrations cr ON m.id = cr.member_id 
           WHERE cr.class_id = ? AND m.status = 'active'""",
        (class_id,)
    )


def get_member_classes(member_id: int):
    """Get classes member is registered for."""
    return execute_query(
        """SELECT gc.*, t.first_name || ' ' || t.last_name as trainer_name, cr.registration_date
           FROM group_classes gc 
           JOIN class_registrations cr ON gc.id = cr.class_id 
           LEFT JOIN trainers t ON gc.trainer_id = t.id 
           WHERE cr.member_id = ? AND gc.is_active = 1""",
        (member_id,)
    )
