from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import datetime, timedelta
import os
import base64

app = Flask(__name__)
app.secret_key = 'secret-key-in-production'

# Configuration
UPLOAD_FOLDER = 'static/photos'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database helper
def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, id, username, role):
        self.id = id
        self.username = username
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    if user:
        return User(user['id'], user['username'], user['role'])
    return None

# Initialize database
def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            payment_amount REAL NOT NULL,
            photo_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create default users if they don't exist
    existing_users = conn.execute('SELECT username FROM users').fetchall()
    if not existing_users:
        owner_hash = generate_password_hash('owner123')
        admin_hash = generate_password_hash('admin123')
        conn.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', 
                    ('owner', owner_hash, 'owner'))
        conn.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', 
                    ('admin', admin_hash, 'admin'))
    
    conn.commit()
    conn.close()

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            user_obj = User(user['id'], user['username'], user['role'])
            login_user(user_obj)
            return redirect(url_for('dashboard'))
        else:
            flash('Perdorues ose fjalekalim i gabuar', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    
    # Get only active and expiring members (not expired)
    today = datetime.now().date().strftime('%Y-%m-%d')
    members = conn.execute('SELECT * FROM members WHERE end_date >= ? ORDER BY end_date ASC', (today,)).fetchall()
    conn.close()
    
    # Calculate expiry status
    today = datetime.now().date()
    members_list = []
    for member in members:
        member_dict = dict(member)
        end_date = datetime.strptime(member['end_date'], '%Y-%m-%d').date()
        days_until_expiry = (end_date - today).days
        
    
        if days_until_expiry <= 3:
            if days_until_expiry == 0:
                member_dict['status'] = 'expires_today'
            else:
                member_dict['status'] = 'expiring_soon'
        else:
            member_dict['status'] = 'active'
        
        member_dict['days_until_expiry'] = days_until_expiry
        member_dict['start_date_formatted'] = datetime.strptime(member['start_date'], '%Y-%m-%d').strftime('%d-%m-%Y')
        member_dict['end_date_formatted'] = datetime.strptime(member['end_date'], '%Y-%m-%d').strftime('%d-%m-%Y')
        members_list.append(member_dict)
    
    return render_template('dashboard.html', members=members_list)

@app.route('/add_member', methods=['GET', 'POST'])
@login_required
def add_member():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form.get('phone', '')
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        payment_amount = request.form['payment_amount']
        
        # Handle photo
        photo_data = request.form.get('photo_data')
        photo_path = None
        
        if photo_data:
            # Extract base64 data
            photo_data = photo_data.split(',')[1]
            photo_bytes = base64.b64decode(photo_data)
            
            # Generate unique filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            photo_filename = f"{name.replace(' ', '_')}_{timestamp}.png"
            photo_path = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
            
            # Save photo
            with open(photo_path, 'wb') as f:
                f.write(photo_bytes)
            
            photo_path = f"photos/{photo_filename}"
        
        # Insert into database
        conn = get_db()
        conn.execute('''
            INSERT INTO members (name, phone, start_date, end_date, payment_amount, photo_path)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, phone, start_date, end_date, payment_amount, photo_path))
        conn.commit()
        conn.close()
        
        flash('Anëtari i ri u shtua me sukses!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_member.html')


@app.route('/edit_member/<int:member_id>', methods=['GET', 'POST'])
@login_required
def edit_member(member_id):
    conn = get_db()
    
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form.get('phone', '')
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        
        # Handle photo update
        photo_data = request.form.get('photo_data')
        if photo_data:
            # Extract base64 data
            photo_data = photo_data.split(',')[1]
            photo_bytes = base64.b64decode(photo_data)
            
            # Generate unique filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            photo_filename = f"{name.replace(' ', '_')}_{timestamp}.jpg"
            photo_path = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
            
            # Save photo
            with open(photo_path, 'wb') as f:
                f.write(photo_bytes)
            
            photo_path_db = f"photos/{photo_filename}"
            
            # Update with new photo
            conn.execute('''
                UPDATE members 
                SET name = ?, phone = ?, start_date = ?, end_date = ?, photo_path = ?
                WHERE id = ?
            ''', (name, phone, start_date, end_date, photo_path_db, member_id))
        else:
            # Update without changing photo
            conn.execute('''
                UPDATE members 
                SET name = ?, phone = ?, start_date = ?, end_date = ?
                WHERE id = ?
            ''', (name, phone, start_date, end_date, member_id))
        
        conn.commit()
        conn.close()
        
        flash('Anëtari u ndryshua me sukses!', 'success')
        return redirect(url_for('dashboard'))
    
    # GET request - show form
    member = conn.execute('SELECT * FROM members WHERE id = ?', (member_id,)).fetchone()
    conn.close()
    
    if not member:
        flash('Anëtari nuk u gjet!', 'error')
        return redirect(url_for('dashboard'))
    
    return render_template('edit_member.html', member=member)

@app.route('/delete_member/<int:member_id>', methods=['POST'])
@login_required
def delete_member(member_id):
    # Only admin can delete
    if current_user.role != 'admin':
        flash('Vetëm admini mund të fshijë anëtarë!', 'error')
        return redirect(url_for('dashboard'))
    
    conn = get_db()
    
    # Get member photo path to delete file
    member = conn.execute('SELECT photo_path FROM members WHERE id = ?', (member_id,)).fetchone()
    
    if member and member['photo_path']:
        photo_full_path = os.path.join('static', member['photo_path'])
        if os.path.exists(photo_full_path):
            os.remove(photo_full_path)
    
    # Delete member
    conn.execute('DELETE FROM members WHERE id = ?', (member_id,))
    conn.commit()
    conn.close()
    
    flash('Anëtari u fshi me sukses!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/previous_members')
@login_required
def previous_members():
    conn = get_db()
    
    # Get expired members
    today = datetime.now().date().strftime('%Y-%m-%d')
    members = conn.execute('SELECT * FROM members WHERE end_date < ? ORDER BY end_date DESC', (today,)).fetchall()
    conn.close()
    
    members_list = []
    for member in members:
        member_dict = dict(member)
        end_date = datetime.strptime(member['end_date'], '%Y-%m-%d').date()
        today_date = datetime.now().date()
        days_expired = (today_date - end_date).days
        member_dict['days_expired'] = days_expired
        member_dict['start_date_formatted'] = datetime.strptime(member['start_date'], '%Y-%m-%d').strftime('%d-%m-%Y')
        member_dict['end_date_formatted'] = datetime.strptime(member['end_date'], '%Y-%m-%d').strftime('%d-%m-%Y')
        members_list.append(member_dict)
    
    return render_template('previous_members.html', members=members_list)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='127.0.0.1', port=5000)