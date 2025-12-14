import sqlite3
from sqlite3 import Error
import hashlib

DB_PATH = "db/db.sqlite"

def create_connection():
    try:
        conn = sqlite3.connect(DB_PATH)
        return conn
    except Error as e:
        print(f"Database connection error: {e}")
        return None

def setup_database():
    conn = create_connection()
    if not conn: return
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_email TEXT NOT NULL,
            receiver_email TEXT NOT NULL,
            subject TEXT,
            body TEXT,
            encrypted INTEGER DEFAULT 0,
            encryption_key_hash TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_starred INTEGER DEFAULT 0,
            is_deleted INTEGER DEFAULT 0,
            is_draft INTEGER DEFAULT 0
        )
    """)

    add_column_if_missing(conn, "emails", "is_starred", "INTEGER DEFAULT 0")
    add_column_if_missing(conn, "emails", "is_deleted", "INTEGER DEFAULT 0")
    add_column_if_missing(conn, "emails", "is_draft", "INTEGER DEFAULT 0")

    conn.commit()
    conn.close()

def add_column_if_missing(conn, table_name, column_name, column_def):
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [info[1] for info in cursor.fetchall()]
    if column_name not in columns:
        try:
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def}")
        except:
            pass
        conn.commit()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(full_name, email, password):
    conn = create_connection()
    if not conn: return False
    cursor = conn.cursor()
    password_hash = hash_password(password)
    try:
        cursor.execute("INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
                       (full_name, email, password_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def validate_login(email, password):
    conn = create_connection()
    if not conn: return None
    cursor = conn.cursor()
    password_hash = hash_password(password)
    cursor.execute("SELECT * FROM users WHERE email=? AND password_hash=?", (email, password_hash))
    user = cursor.fetchone()
    conn.close()
    return user

def save_email(sender_email, receiver_email, subject, body, encrypted=0, encryption_key_hash=None, is_draft=0):
    conn = create_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO emails (sender_email, receiver_email, subject, body, encrypted, encryption_key_hash, is_draft)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (sender_email, receiver_email, subject, body, encrypted, encryption_key_hash, is_draft))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving: {e}")
        return False
    finally:
        conn.close()

def get_emails_by_folder(user_email, folder="Inbox", search_query=""):
    conn = create_connection()
    cursor = conn.cursor()
    
    query = "SELECT id, sender_email, subject, timestamp, encrypted, is_starred, receiver_email FROM emails WHERE is_deleted=0"
    params = []

    if folder == "Inbox":
        query += " AND receiver_email=? AND is_draft=0"
        params.append(user_email)
    elif folder == "Sent":
        query += " AND sender_email=? AND is_draft=0"
        params.append(user_email)
    elif folder == "Drafts":
        query += " AND sender_email=? AND is_draft=1"
        params.append(user_email)
    elif folder == "Starred":
        query += " AND (receiver_email=? OR sender_email=?) AND is_starred=1"
        params.append(user_email)
        params.append(user_email)

    if search_query:
        query += " AND (sender_email LIKE ? OR subject LIKE ?)"
        params.append(f"%{search_query}%")
        params.append(f"%{search_query}%")

    query += " ORDER BY timestamp DESC"
    
    cursor.execute(query, tuple(params))
    emails = cursor.fetchall()
    conn.close()
    return emails

def toggle_star_status(email_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT is_starred FROM emails WHERE id=?", (email_id,))
    res = cursor.fetchone()
    if res:
        new_status = 0 if res[0] == 1 else 1
        cursor.execute("UPDATE emails SET is_starred=? WHERE id=?", (new_status, email_id))
        conn.commit()
    conn.close()

def delete_emails_by_id(id_list):
    if not id_list: return
    conn = create_connection()
    cursor = conn.cursor()
    placeholders = ', '.join('?' for _ in id_list)
    sql = f"UPDATE emails SET is_deleted=1 WHERE id IN ({placeholders})"
    cursor.execute(sql, id_list)
    conn.commit()
    conn.close()

# --- GÜVENLİ FONKSİYON (Sadece İletişime Geçilenleri Getirir) ---
def get_user_contacts(current_user_email):
    """
    Sadece kullanıcının daha önce mail attığı veya mail aldığı
    kişilerin listesini döndürür. (Rehber mantığı)
    """
    conn = create_connection()
    if not conn: return []
    cursor = conn.cursor()
    
    # 1. Sen kime mail attın?
    cursor.execute("SELECT receiver_email FROM emails WHERE sender_email=?", (current_user_email,))
    sent_contacts = {row[0] for row in cursor.fetchall()}
    
    # 2. Kim sana mail attı?
    cursor.execute("SELECT sender_email FROM emails WHERE receiver_email=?", (current_user_email,))
    received_contacts = {row[0] for row in cursor.fetchall()}
    
    conn.close()
    
    # Kümeleri birleştir (Tekrar edenleri siler)
    all_contacts = list(sent_contacts.union(received_contacts))
    return all_contacts