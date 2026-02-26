# RAK FitManage - Offline Gym Management Software

A complete **offline** gym management system designed for small to medium fitness centers. Runs fully on a local computer or LAN without internet access.

## Features

- **Authentication & User Roles**: Admin, Staff, Trainer with password encryption and activity logs
- **Dashboard**: Total members, active/expired counts, daily/monthly revenue, attendance, charts
- **Member Management**: Add, edit, delete members; auto Member ID; photo upload; freeze option
- **Membership Plans**: 1/3/6/12 month plans; custom pricing; auto expiration
- **Payments**: Cash, GCash, Card; receipts; payment history; discounts
- **Attendance**: Manual check-in/out; date-time logs
- **Trainers**: Manage trainers; assign members; track sessions
- **Classes**: Group classes; assign trainers; schedule; capacity; registration
- **Inventory**: Equipment tracking; condition monitoring; supplements/merchandise; low stock alerts
- **Reports**: Daily/monthly revenue; active/expired members; attendance; PDF/Excel export
- **Backup**: Manual backup to folder; restore; data encryption

## Requirements

- Python 3.8+
- PyQt5
- SQLite (included with Python)

## Installation

1. Install Python 3.8 or newer from [python.org](https://python.org)

2. Open terminal/command prompt and navigate to the project folder:
   ```
   cd C:\Users\Nitro\GymManagementSystem
   ```

3. Create virtual environment (optional but recommended):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```

4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

5. Run the application:
   ```
   python main.py
   ```

## Default Login

- **Username**: `admin`
- **Password**: `admin123`

**Change the password immediately after first login** via User Management (Admin only).

## Data Storage

All data is stored locally in:
- `data/gym.db` - SQLite database
- `data/member_photos/` - Member photos
- `data/backups/` - Backup files
- `data/receipts/` - Generated receipts

## Local Network Setup

To use on multiple computers in your gym:

1. Share the `data` folder on the main computer (e.g. `\\SERVER\GymData`)
2. Modify `config.py` to point `DB_PATH` to the shared folder
3. Install the application on each computer
4. Ensure all computers can access the shared folder

**Note**: Only one user should run the app at a time when sharing a single database file, or use a network SQLite solution.

## Technology Stack

- **UI**: PyQt5
- **Database**: SQLite
- **Charts**: Matplotlib
- **PDF**: ReportLab
- **Excel**: OpenPyXL
- **Encryption**: Cryptography (Fernet)

## License

For personal and commercial use within your fitness center.
