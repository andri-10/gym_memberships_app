# Gym Management System

A lightweight, local gym membership management application built with Python Flask and SQLite. Designed to run on a single computer with camera integration for member photos.

## Features

- 👤 **Role-Based Access Control**
  - Owner: Add/edit members, view dashboard
  - Admin: Full control including member deletion

- 📸 **Camera Integration**
  - Capture member photos directly from laptop camera
  - Automatic image compression for optimal storage

- ⏰ **Membership Tracking**
  - Automatic expiry warnings (3 days before end date)
  - Color-coded status indicators (Active/Expiring/Expired)
  - Separate view for expired members (Anëtarë të Mëparshëm)

- ✏️ **Member Management**
  - Add new members with photos
  - Edit member details and dates
  - Delete members (admin only)
  - Payment tracking

## Tech Stack

- **Backend:** Python 3.8+, Flask, SQLite3
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Authentication:** Flask-Login with password hashing

## Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/gym-app.git
cd gym-app
```

2. Create virtual environment:
```bash
python -m venv venv
```

3. Activate virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run the application:
```bash
python app.py
```

6. Access the app at: `http://127.0.0.1:5000`

## Quick Start (Windows)

Simply double-click `launch.bat` to start the application automatically.

## Default Credentials

- **Owner:** username: `owner` / password: `owner123`
- **Admin:** username: `admin` / password: `admin123`

⚠️ **Important:** Change these passwords after first login!

## Project Structure
```
gym-app/
├── app.py                 # Main Flask application
├── database.db           # SQLite database (auto-created)
├── requirements.txt      # Python dependencies
├── launch.bat           # Windows launcher script
├── static/
│   ├── css/
│   │   └── style.css    # Custom styles
│   ├── js/
│   │   └── camera.js    # Camera functionality
│   └── photos/          # Member photos storage
└── templates/
    ├── login.html
    ├── dashboard.html
    ├── add_member.html
    ├── edit_member.html
    └── previous_members.html
```

## Usage

1. **Login** with owner or admin credentials
2. **Add Members** - Click "Add New Member" and fill in details
3. **Capture Photo** - Use "Start Camera" to take member photos
4. **Edit Members** - Click "Edit" on any member card (owner and admin)
5. **Delete Members** - Available only for admin role
6. **View Expired Members** - Click "Anëtarë të Mëparshëm" in navbar

## Date Format

All dates are displayed in DD-MM-YYYY format.

## Features in Detail

### Automatic Expiry Detection
- Members expiring within 3 days show yellow warning badge
- Expired members automatically move to "Previous Members" page
- Active members remain on main dashboard

### Role Permissions
| Feature | Owner | Admin |
|---------|-------|-------|
| Add Members | ✅ | ✅ |
| Edit Members | ✅ | ✅ |
| Delete Members | ❌ | ✅ |
| View Dashboard | ✅ | ✅ |
| View Expired Members | ✅ | ✅ |

## Security Notes

- Passwords are hashed using Werkzeug security
- Session-based authentication with Flask-Login
- Designed for local network use only
- Not recommended for public internet deployment without additional security measures

## License

MIT License - Feel free to modify and use for your gym!

## Author

Developed by Andri

## Contributing

This is a local application designed for specific gym use. For improvements or bug reports, please open an issue.