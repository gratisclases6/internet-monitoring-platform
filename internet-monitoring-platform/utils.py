import sqlite3, os, subprocess, platform
from werkzeug.security import generate_password_hash

def get_db(db_path):
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con

def init_db(db_path):
    first_time = not os.path.exists(db_path)
    db_dir = os.path.dirname(db_path)
    os.makedirs(db_dir, exist_ok=True)
    db = get_db(db_path)
    cur = db.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        role TEXT
    )''')
    db.commit()
    cur.execute("SELECT id FROM users WHERE username = ?", ('admin',))
    if not cur.fetchone():
        cur.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    ('admin', generate_password_hash('Kleopatra.1'), 'admin'))
        db.commit()
    return db

def allowed_file(filename):
    allowed = ('.png', '.jpg', '.jpeg', '.gif', '.svg')
    return filename and any(filename.lower().endswith(ext) for ext in allowed)

def ping_host(host, count=3, timeout=2):
    system = platform.system().lower()
    if system == 'windows':
        cmd = ['ping', '-n', str(count), '-w', str(timeout*1000), host]
    else:
        cmd = ['ping', '-c', str(count), '-W', str(timeout), host]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    return proc.stdout if proc.returncode == 0 else proc.stdout + '\\n(exit code:  proc.returncode
