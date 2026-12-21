"""Database layer for Campus Complaint & Maintenance Management System (CCMS).
Single database type: SQLite. 4 tables (limit: 5). Roles: student, admin (limit: 2)."""
import sqlite3, hashlib
from datetime import datetime

DB_PATH = "ccms.db"
STATUSES = ["Pending", "In Progress", "Resolved"]
CATEGORIES = ["Classroom", "Laboratory", "Furniture", "Electricity", "Internet"]
PRIORITIES = ["Low", "Medium", "High"]

def conn(path=None):
    c = sqlite3.connect(path or DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c

def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()

def init_db(path=None):
    c = conn(path)
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        reg_no TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('student','admin')));
    CREATE TABLE IF NOT EXISTS categories(
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL);
    CREATE TABLE IF NOT EXISTS complaints(
        complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(user_id),
        category_id INTEGER NOT NULL REFERENCES categories(category_id),
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        location TEXT NOT NULL,
        priority TEXT NOT NULL DEFAULT 'Medium',
        status TEXT NOT NULL DEFAULT 'Pending',
        created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS status_log(
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        complaint_id INTEGER NOT NULL REFERENCES complaints(complaint_id),
        old_status TEXT, new_status TEXT NOT NULL,
        remarks TEXT, changed_at TEXT NOT NULL);
    """)
    for cat in CATEGORIES:
        c.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)", (cat,))
    c.execute("INSERT OR IGNORE INTO users(reg_no,name,password_hash,role) VALUES(?,?,?,?)",
              ("admin", "Maintenance Admin", hash_pw("admin123"), "admin"))
    c.execute("INSERT OR IGNORE INTO users(reg_no,name,password_hash,role) VALUES(?,?,?,?)",
              ("FA23-BSE-129", "Ahmad Hussain", hash_pw("student123"), "student"))
    c.commit(); c.close()

# ---------- Module 1: Authentication ----------
def login(reg_no, password, path=None):
    c = conn(path)
    r = c.execute("SELECT * FROM users WHERE reg_no=? AND password_hash=?",
                  (reg_no.strip(), hash_pw(password))).fetchone()
    c.close()
    return dict(r) if r else None

def register_student(reg_no, name, password, path=None):
    if not reg_no.strip() or not name.strip() or len(password) < 6:
        raise ValueError("Reg no, name required and password must be at least 6 characters")
    c = conn(path)
    try:
        c.execute("INSERT INTO users(reg_no,name,password_hash,role) VALUES(?,?,?, 'student')",
                  (reg_no.strip(), name.strip(), hash_pw(password)))
        c.commit()
    except sqlite3.IntegrityError:
        raise ValueError("Registration number already exists")
    finally:
        c.close()

# ---------- Module 2: Complaint submission & tracking (student) ----------
def submit_complaint(user_id, category, title, description, location, priority="Medium", path=None):
    if not title.strip() or not description.strip() or not location.strip():
        raise ValueError("Title, description and location are mandatory")
    if priority not in PRIORITIES:
        raise ValueError("Invalid priority")
    c = conn(path)
    cat = c.execute("SELECT category_id FROM categories WHERE name=?", (category,)).fetchone()
    if not cat:
        c.close(); raise ValueError("Invalid category")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = c.execute("""INSERT INTO complaints(user_id,category_id,title,description,location,priority,status,created_at)
                       VALUES(?,?,?,?,?,?, 'Pending', ?)""",
                    (user_id, cat["category_id"], title.strip(), description.strip(), location.strip(), priority, now))
    cid = cur.lastrowid
    c.execute("INSERT INTO status_log(complaint_id,old_status,new_status,remarks,changed_at) VALUES(?,?,?,?,?)",
              (cid, None, "Pending", "Complaint submitted", now))
    c.commit(); c.close()
    return cid

def my_complaints(user_id, path=None):
    c = conn(path)
    rows = c.execute("""SELECT c.complaint_id, g.name AS category, c.title, c.location, c.priority, c.status, c.created_at
                        FROM complaints c JOIN categories g USING(category_id)
                        WHERE c.user_id=? ORDER BY c.complaint_id DESC""", (user_id,)).fetchall()
    c.close(); return [dict(r) for r in rows]

# ---------- Module 3: Administration & summary report ----------
def all_complaints(status=None, category=None, search=None, path=None):
    q = """SELECT c.complaint_id, u.reg_no, g.name AS category, c.title, c.description, c.location,
                  c.priority, c.status, c.created_at
           FROM complaints c JOIN users u USING(user_id) JOIN categories g USING(category_id) WHERE 1=1"""
    args = []
    if status and status != "All": q += " AND c.status=?"; args.append(status)
    if category and category != "All": q += " AND g.name=?"; args.append(category)
    if search: q += " AND (c.title LIKE ? OR c.description LIKE ? OR c.location LIKE ?)"; args += [f"%{search}%"]*3
    q += " ORDER BY c.complaint_id DESC"
    c = conn(path); rows = c.execute(q, args).fetchall(); c.close()
    return [dict(r) for r in rows]

def update_status(complaint_id, new_status, remarks="", path=None):
    if new_status not in STATUSES:
        raise ValueError("Invalid status")
    c = conn(path)
    row = c.execute("SELECT status FROM complaints WHERE complaint_id=?", (complaint_id,)).fetchone()
    if not row:
        c.close(); raise ValueError("Complaint not found")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("UPDATE complaints SET status=? WHERE complaint_id=?", (new_status, complaint_id))
    c.execute("INSERT INTO status_log(complaint_id,old_status,new_status,remarks,changed_at) VALUES(?,?,?,?,?)",
              (complaint_id, row["status"], new_status, remarks, now))
    c.commit(); c.close()

def status_history(complaint_id, path=None):
    c = conn(path)
    rows = c.execute("SELECT old_status,new_status,remarks,changed_at FROM status_log WHERE complaint_id=? ORDER BY log_id",
                     (complaint_id,)).fetchall()
    c.close(); return [dict(r) for r in rows]

def summary(path=None):
    c = conn(path)
    total = c.execute("SELECT COUNT(*) n FROM complaints").fetchone()["n"]
    by_status = {s: 0 for s in STATUSES}
    for r in c.execute("SELECT status, COUNT(*) n FROM complaints GROUP BY status"): by_status[r["status"]] = r["n"]
    by_cat = {k: 0 for k in CATEGORIES}
    for r in c.execute("SELECT g.name, COUNT(*) n FROM complaints c JOIN categories g USING(category_id) GROUP BY g.name"):
        by_cat[r["name"]] = r["n"]
    c.close()
    rate = round(100 * by_status["Resolved"] / total, 1) if total else 0.0
    return {"total": total, "by_status": by_status, "by_category": by_cat, "resolution_rate": rate}
