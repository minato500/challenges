from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import os
from datetime import datetime
import re
import sqlite3
import secrets
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'defcon{anya_forger_s4ys_1ts_a_c00l_lfi}'

# Setup Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR, exist_ok=True)

DB_PATH = os.path.join(os.path.dirname(__file__), 'users.db')

def init_db():
    """Initialize the user database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, username FROM users WHERE id = ?', (user_id,))
    user_data = cursor.fetchone()
    conn.close()
    if user_data:
        return User(user_data[0], user_data[1])
    return None

init_db()

@app.template_filter('timestamp_to_date')
def timestamp_to_date_filter(timestamp):
    """Convert timestamp to formatted date string"""
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M')

def get_file_preview(content, max_length=180):
    """Get preview of file content"""
    if len(content) > max_length:
        return content[:max_length] + '...'
    return content

def sanitize_filename(filename):
    """Sanitize filename for display"""
    return re.sub(r'[^a-zA-Z0-9_\-]', '_', filename)

@app.route('/')
@app.route('/index')
@login_required
def index():
    """Dashboard showing all notes"""
    notes = []
    vuln_types = ['csrf', 'idor', 'nosqli', 'rce', 'sqli', 'ssrf', 'ssti', 'xss', 'xxe']
    
    if os.path.exists(UPLOAD_DIR):
        for vuln_type in vuln_types:
            vuln_path = os.path.join(UPLOAD_DIR, vuln_type)
            if os.path.exists(vuln_path):
                if os.path.isfile(vuln_path):
                    try:
                        with open(vuln_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            preview = get_file_preview(content)
                        
                        notes.append({
                            'filename': vuln_type,
                            'display_name': f'[{vuln_type.upper()}]',
                            'preview': preview,
                            'size': os.path.getsize(vuln_path),
                            'modified': os.path.getmtime(vuln_path),
                            'type': 'global'
                        })
                    except Exception:
                        continue
                elif os.path.isdir(vuln_path):
                    for filename in os.listdir(vuln_path):
                        filepath = os.path.join(vuln_path, filename)
                        if os.path.isfile(filepath):
                            try:
                                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                                    content = f.read()
                                    preview = get_file_preview(content)
                                
                                notes.append({
                                    'filename': f'{vuln_type}/{filename}',
                                    'display_name': f'[{vuln_type.upper()}] {filename}',
                                    'preview': preview,
                                    'size': os.path.getsize(filepath),
                                    'modified': os.path.getmtime(filepath),
                                    'type': 'global'
                                })
                            except Exception:
                                continue
        
        user_prefix = f'user_{current_user.id}_'
        for filename in os.listdir(UPLOAD_DIR):
            filepath = os.path.join(UPLOAD_DIR, filename)
            
            if os.path.isdir(filepath) or not filename.startswith(user_prefix):
                continue
            
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    preview = get_file_preview(content)
                
                display_name = filename[len(user_prefix):] 
                
                notes.append({
                    'filename': filename,
                    'display_name': display_name,
                    'preview': preview,
                    'size': os.path.getsize(filepath),
                    'modified': os.path.getmtime(filepath),
                    'type': 'user'
                })
            except Exception:
                continue
    
    notes.sort(key=lambda x: x['modified'], reverse=True)
    return render_template('index.html', notes=notes)

@app.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create a new note"""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        
        if not title:
            flash('Title is required.', 'error')
            return redirect(url_for('create'))
        
        if not content:
            flash('Content cannot be empty.', 'error')
            return redirect(url_for('create'))
        
        safe_title = sanitize_filename(title)
        if not safe_title:
            safe_title = f'note_{int(datetime.now().timestamp())}'
        
        filename = f'user_{current_user.id}_{safe_title}'
        filepath = os.path.join(UPLOAD_DIR, filename)
        
        if os.path.exists(filepath):
            filename = f'user_{current_user.id}_{safe_title}_{int(datetime.now().timestamp())}'
            filepath = os.path.join(UPLOAD_DIR, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        flash('Note saved successfully!', 'success')
        return redirect(url_for('index'))
    
    return render_template('create.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Username and password are required.', 'error')
            return redirect(url_for('login'))
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, password_hash FROM users WHERE username = ?', (username,))
        user_data = cursor.fetchone()
        conn.close()
        
        if user_data and check_password_hash(user_data[2], password):
            user = User(user_data[0], user_data[1])
            login_user(user)
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('index'))
        else:
            flash('Invalid username or password.', 'error')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not username or not password:
            flash('Username and password are required.', 'error')
            return redirect(url_for('register'))
        
        if len(username) < 3:
            flash('Username must be at least 3 characters long.', 'error')
            return redirect(url_for('register'))
        
        if len(password) < 8:
            flash('Password must be at least 8 characters long.', 'error')
            return redirect(url_for('register'))
        
        if not any(c.isupper() for c in password):
            flash('Password must contain at least one uppercase letter.', 'error')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('register'))
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            conn.close()
            flash('Username already exists.', 'error')
            return redirect(url_for('register'))
        
        password_hash = generate_password_hash(password)
        cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, password_hash))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        
        user = User(user_id, username)
        login_user(user)
        flash('Registration successful! Welcome!', 'success')
        return redirect(url_for('index'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/view')
@login_required
def view_file():
    """View file content - VULNERABLE TO LFI (Local File Inclusion)"""
    filename = request.args.get('file', '')
    
    if not filename:
        flash('No file specified.', 'error')
        return redirect(url_for('index'))
    
    if filename.startswith('/'):
        flash('Error reading file.', 'error')
        return redirect(url_for('index'))
    
    filename = filename.replace('../', '')
    
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    if not os.path.exists(filepath):
        flash(f'File does not exist.', 'error')
        return redirect(url_for('index'))
    
    if 'users.db' in filepath:
        flash('Error reading file. The intended flag is not in the database.', 'error')
        return redirect(url_for('index'))
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        return render_template('view_file.html', filename=filename, content=content)
    except Exception as e:
        flash(f'Error reading file.', 'error')
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
