from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
import os
from werkzeug.security import generate_password_hash, check_password_hash
from utils import init_db, get_db, ping_host, allowed_file

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cambia-esto'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
DB_PATH = os.path.join(BASE_DIR, 'instance', 'app.sqlite3')
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

init_db(DB_PATH)

def current_user():
    user_id = session.get('user_id')
    if not user_id:
        return None
    db = get_db(DB_PATH)
    cur = db.execute("SELECT id, username, role FROM users WHERE id = ?", (user_id,))
    return cur.fetchone()

def login_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            flash('Por favor inicia sesión.', 'warning')
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        u = current_user()
        if not u or u['role'] != 'admin':
            flash('Acceso denegado.', 'danger')
            return redirect(url_for('index'))
        return fn(*args, **kwargs)
    return wrapper

@app.route('/')
@login_required
def index():
    return render_template('index.html', user=current_user())

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db(DB_PATH)
        cur = db.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        if row and check_password_hash(row['password_hash'], password):
            session['user_id'] = row['id']
            flash('Bienvenido, ' + username, 'success')
            return redirect(url_for('index'))
        flash('Usuario o contraseña incorrectos', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada.', 'info')
    return redirect(url_for('login'))

@app.route('/ping', methods=['GET','POST'])
@login_required
def ping():
    result = None
    if request.method == 'POST':
        host = request.form.get('host')
        result = ping_host(host)
    return render_template('ping.html', result=result)

@app.route('/users')
@admin_required
def users():
    db = get_db(DB_PATH)
    cur = db.execute("SELECT id, username, role FROM users")
    return render_template('users.html', users=cur.fetchall())

if __name__ == '__main__':
    app.run(debug=True)
