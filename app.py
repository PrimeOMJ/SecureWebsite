# Import Flask and web functionality tools
from flask import Flask, render_template_string, request, redirect, url_for, session, flash, get_flashed_messages, send_from_directory
# Import password hashing tools for security (never store plain text passwords)
from werkzeug.security import generate_password_hash, check_password_hash
# Import secure filename handling to prevent path traversal attacks
from werkzeug.utils import secure_filename
# Import decorator tools for route protection
from functools import wraps
# Import SQLite for database operations
import sqlite3
# Import OS for file and directory operations
import os
# Import secrets for generating secure random tokens
import secrets

# Create the Flask application instance
app = Flask(__name__)
# Secret key for signing session cookies (prevents cookie tampering)
app.secret_key = 'your-secret-key-here'
# Folder where uploaded profile pictures will be stored
app.config['UPLOAD_FOLDER'] = 'static/uploads'
# Maximum file size for uploads (2MB) - prevents denial of service attacks
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024
# Only allow these image file types - prevents malicious file uploads
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Create required folders if they don't exist
os.makedirs('instance', exist_ok=True)
os.makedirs('static/uploads', exist_ok=True)

# Get database connection - returns a row that can be accessed like a dictionary
def get_db():
    conn = sqlite3.connect('instance/users.db')
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database with users table and create admin account
 # Create users table with all necessary fields
  # Create admin user with hashed password (Admin123!)
def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            profile_pic TEXT DEFAULT NULL
        )
    ''')
    admin_pass = generate_password_hash('Admin123!')
    try:
        conn.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                    ('admin', admin_pass, 'admin'))
    except:
        pass
    conn.commit()
    conn.close()

# Run database initialization when app starts
init_db()

# Decorator that requires user to be logged in to access a page
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# Check if uploaded file has an allowed extension (security measure)
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# ==================== HOME PAGE ====================
@app.route('/')   # Main landing page route
def home():
    if 'user_id' in session:   # Show different content if user is logged in
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>SecureLogin</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                }}
                .glass-card {{
                    background: rgba(255, 255, 255, 0.95);
                    backdrop-filter: blur(10px);
                    border-radius: 20px;
                    padding: 40px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    text-align: center;
                    max-width: 500px;
                    width: 90%;
                    animation: fadeIn 0.5s ease-out;
                }}
                @keyframes fadeIn {{
                    from {{ opacity: 0; transform: translateY(20px); }}
                    to {{ opacity: 1; transform: translateY(0); }}
                }}
                h1 {{
                    color: #667eea;
                    margin-bottom: 10px;
                    font-size: 2.5em;
                }}
                .subtitle {{
                    color: #666;
                    margin-bottom: 30px;
                }}
                .btn {{
                    display: inline-block;
                    padding: 12px 30px;
                    margin: 10px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    text-decoration: none;
                    border-radius: 50px;
                    transition: transform 0.3s, box-shadow 0.3s;
                    font-weight: 500;
                }}
                .btn:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
                }}
                .welcome-text {{
                    color: #4CAF50;
                    margin: 20px 0;
                }}
            </style>
        </head>
        <body>
            <div class="glass-card">
                <h1>🔐 SecureLogin</h1>
                <div class="welcome-text">Welcome back, {session['username']}!</div>
                <p>Role: <strong>{session['role']}</strong></p>
                <a href="/dashboard" class="btn">Go to Dashboard</a>
                <a href="/logout" class="btn">Logout</a>
            </div>
        </body>
        </html>
        '''
    else:
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>SecureLogin</title>
            <style>
                * { margin: 0; padding: 0; box-sizing: border-box; }
                body {
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                }
                .glass-card {
                    background: rgba(255, 255, 255, 0.95);
                    backdrop-filter: blur(10px);
                    border-radius: 20px;
                    padding: 50px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    text-align: center;
                    max-width: 500px;
                    width: 90%;
                    animation: fadeIn 0.5s ease-out;
                }
                @keyframes fadeIn {
                    from { opacity: 0; transform: translateY(20px); }
                    to { opacity: 1; transform: translateY(0); }
                }
                h1 {
                    color: #667eea;
                    margin-bottom: 10px;
                    font-size: 2.5em;
                }
                .subtitle {
                    color: #666;
                    margin-bottom: 30px;
                }
                .btn {
                    display: inline-block;
                    padding: 12px 30px;
                    margin: 10px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    text-decoration: none;
                    border-radius: 50px;
                    transition: transform 0.3s, box-shadow 0.3s;
                    font-weight: 500;
                }
                .btn:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
                }
                .test-account {
                    margin-top: 20px;
                    padding: 15px;
                    background: #f0f0f0;
                    border-radius: 10px;
                    font-size: 14px;
                }
            </style>
        </head>
        <body>
            <div class="glass-card">
                <h1>🔐 SecureLogin</h1>
                <p class="subtitle">Enterprise-grade security</p>
                <a href="/login" class="btn">Login</a>
                <a href="/register" class="btn">Register</a>
                <div class="test-account">
                    <strong>Test Account</strong><br>
                    Username: admin<br>
                    Password: Admin123!
                </div>
            </div>
        </body>
        </html>
        '''

# ==================== LOGIN PAGE ====================
@app.route('/login', methods=['GET', 'POST'])    # Supports both viewing form and submitting 
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        db = get_db()     # Parameterized query prevents SQL injection (the ? is a placeholder)
        user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()    # Handle form submission
        db.close()
        
          # Verify password using hash comparison (never compare plain text)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    # Get flash messages  # Display flash messages (temporary notifications to user)
    messages = []
    for msg in get_flashed_messages(with_categories=True):
        messages.append(msg)
    
    message_html = ''
    for cat, msg in messages:   
        color = '#4CAF50' if cat == 'success' else '#f44336'
        message_html += f'<div style="color:{color}; margin-bottom:15px;">{msg}</div>'
    
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login - SecureLogin</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
            }}
            .glass-card {{
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                width: 400px;
                animation: fadeIn 0.5s ease-out;
            }}
            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(20px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            h2 {{
                color: #667eea;
                text-align: center;
                margin-bottom: 30px;
            }}
            input {{
                width: 100%;
                padding: 12px;
                margin: 10px 0;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                font-size: 14px;
                transition: border-color 0.3s;
            }}
            input:focus {{
                outline: none;
                border-color: #667eea;
            }}
            button {{
                width: 100%;
                padding: 12px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 50px;
                cursor: pointer;
                font-size: 16px;
                font-weight: 500;
                margin-top: 10px;
                transition: transform 0.3s;
            }}
            button:hover {{
                transform: translateY(-2px);
            }}
            .links {{
                text-align: center;
                margin-top: 20px;
            }}
            .links a {{
                color: #667eea;
                text-decoration: none;
                margin: 0 10px;
            }}
            .links a:hover {{
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <div class="glass-card">
            <h2>Welcome Back</h2>
            {message_html}
            <form method="POST">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Login</button>
            </form>
            <div class="links">
                <a href="/">Home</a> | <a href="/register">Register</a>
            </div>
        </div>
    </body>
    </html>
    '''

# ==================== REGISTER PAGE ====================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if len(username) < 3:    # Input validation - prevent weak credentials
            flash('Username must be at least 3 characters', 'error')
            return redirect(url_for('register'))
        
        if len(password) < 8:
            flash('Password must be at least 8 characters', 'error')
            return redirect(url_for('register'))
        
        password_hash = generate_password_hash(password)        # Hash password before storing (never store plain text!)
        
        db = get_db()
        try:
            db.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, password_hash))     # Insert new user into database
            db.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists', 'error')
        finally:
            db.close()
    
    # Get flash messages   # Display any flash messages
    messages = []
    for msg in get_flashed_messages(with_categories=True):
        messages.append(msg)
    
    message_html = ''
    for cat, msg in messages:
        color = '#4CAF50' if cat == 'success' else '#f44336'
        message_html += f'<div style="color:{color}; margin-bottom:15px;">{msg}</div>'
    
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Register - SecureLogin</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
            }}
            .glass-card {{
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                width: 400px;
                animation: fadeIn 0.5s ease-out;
            }}
            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(20px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            h2 {{
                color: #667eea;
                text-align: center;
                margin-bottom: 30px;
            }}
            input {{
                width: 100%;
                padding: 12px;
                margin: 10px 0;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                font-size: 14px;
                transition: border-color 0.3s;
            }}
            input:focus {{
                outline: none;
                border-color: #667eea;
            }}
            button {{
                width: 100%;
                padding: 12px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 50px;
                cursor: pointer;
                font-size: 16px;
                font-weight: 500;
                margin-top: 10px;
                transition: transform 0.3s;
            }}
            button:hover {{
                transform: translateY(-2px);
            }}
            .links {{
                text-align: center;
                margin-top: 20px;
            }}
            .links a {{
                color: #667eea;
                text-decoration: none;
                margin: 0 10px;
            }}
            .links a:hover {{
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <div class="glass-card">
            <h2>Create Account</h2>
            {message_html}
            <form method="POST">
                <input type="text" name="username" placeholder="Username (min 3 chars)" required>
                <input type="password" name="password" placeholder="Password (min 8 chars)" required>
                <button type="submit">Register</button>
            </form>
            <div class="links">
                <a href="/">Home</a> | <a href="/login">Login</a>
            </div>
        </div>
    </body>
    </html>
    '''

# ==================== DASHBOARD PAGE ====================
@app.route('/dashboard')
@login_required    # This page requires login - redirects if not logged in
def dashboard():
    admin_badge = '<span style="background: gold; color: #333; padding: 5px 15px; border-radius: 20px; font-weight: bold; margin-left: 10px;">👑 ADMIN</span>' if session['role'] == 'admin' else ''
    
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard - SecureLogin</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
            }}
            .glass-card {{
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 50px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                text-align: center;
                max-width: 600px;
                width: 90%;
                animation: fadeIn 0.5s ease-out;
            }}
            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(20px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            h2 {{
                color: #333;
                margin-bottom: 20px;
            }}
            .user-info {{
                background: #f5f5f5;
                padding: 20px;
                border-radius: 15px;
                margin: 20px 0;
            }}
            .btn {{
                display: inline-block;
                padding: 12px 25px;
                margin: 10px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                text-decoration: none;
                border-radius: 50px;
                transition: transform 0.3s;
                font-weight: 500;
            }}
            .btn:hover {{
                transform: translateY(-2px);
            }}
        </style>
    </head>
    <body>
        <div class="glass-card">
            <h2>Welcome, {session['username']}! 🎉</h2>
            <div class="user-info">
                <p><strong>Role:</strong> {session['role']} {admin_badge}</p>
                <p><strong>User ID:</strong> {session['user_id']}</p>
            </div>
            <div>
                <a href="/profile" class="btn">📸 My Profile</a>
                <a href="/" class="btn">🏠 Home</a>
                <a href="/logout" class="btn">🚪 Logout</a>
            </div>
        </div>
    </body>
    </html>
    '''

# ==================== PROFILE PAGE ====================
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    if request.method == 'POST':
        if 'profile_pic' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('profile'))
        
        file = request.files['profile_pic']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('profile'))
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            unique = f"{session['user_id']}_{secrets.token_hex(8)}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique))
            db.execute('UPDATE users SET profile_pic = ? WHERE id = ?', (unique, session['user_id']))
            db.commit()
            flash('Profile picture uploaded!', 'success')
        else:
            flash('Invalid file type. Use PNG, JPG, JPEG, GIF', 'error')
    
    db.close()
    
    # Get flash messages
    messages = []
    for msg in get_flashed_messages(with_categories=True):
        messages.append(msg)
    
    message_html = ''
    for cat, msg in messages:
        color = '#4CAF50' if cat == 'success' else '#f44336'
        message_html += f'<div style="color:{color}; margin:10px 0;">{msg}</div>'
    
    pic_html = ''
    if user['profile_pic']:
        pic_html = f'<img src="/uploads/{user["profile_pic"]}" style="width: 150px; height: 150px; border-radius: 50%; object-fit: cover; margin: 20px auto; border: 4px solid #667eea;">'
    else:
        pic_html = f'<div style="width: 150px; height: 150px; border-radius: 50%; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; font-size: 48px; color: white; margin: 20px auto;">{user["username"][0].upper()}</div>'
    
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Profile - SecureLogin</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
            }}
            .glass-card {{
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                width: 500px;
                text-align: center;
                animation: fadeIn 0.5s ease-out;
            }}
            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(20px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            h2 {{
                color: #667eea;
                margin-bottom: 20px;
            }}
            .info {{
                background: #f5f5f5;
                padding: 20px;
                border-radius: 15px;
                margin: 20px 0;
                text-align: left;
            }}
            .info p {{
                margin: 8px 0;
            }}
            input[type="file"] {{
                margin: 15px 0;
                padding: 10px;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                width: 100%;
            }}
            .btn {{
                display: inline-block;
                padding: 10px 20px;
                margin: 5px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                text-decoration: none;
                border-radius: 50px;
                border: none;
                cursor: pointer;
                transition: transform 0.3s;
            }}
            .btn:hover {{
                transform: translateY(-2px);
            }}
            .btn-danger {{
                background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%);
            }}
        </style>
    </head>
    <body>
        <div class="glass-card">
            <h2>👤 {user['username']}'s Profile</h2>
            
            {pic_html}
            
            <div class="info">
                <p><strong>Username:</strong> {user['username']}</p>
                <p><strong>Role:</strong> {user['role']}</p>
            </div>
            
            {message_html}
            
            <form method="POST" enctype="multipart/form-data">
                <input type="file" name="profile_pic" accept="image/png,image/jpeg,image/jpg,image/gif">
                <button type="submit" class="btn">📸 Upload Picture</button>
            </form>
            
            <div style="margin-top: 20px;">
                <a href="/dashboard" class="btn">Dashboard</a>
                <a href="/logout" class="btn btn-danger">Logout</a>
            </div>
        </div>
    </body>
    </html>
    '''

# Serve uploaded files securely from the uploads folder
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Logout route - clears session data
@app.route('/logout')
def logout():
    session.clear()  # Remove all session data (logs user out)
    flash('You have been logged out', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 SECURELOGIN - BEAUTIFUL VERSION")
    print("="*50)
    print("🌐 http://127.0.0.1:5000")
    print("👤 admin / Admin123!")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)