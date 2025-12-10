import sqlite3
import secrets
import string
from datetime import datetime
from typing import Optional, List, Dict
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "users.db"

def init_db():
    """Инициализация БД"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            email TEXT,
            created_at TEXT NOT NULL,
            must_change_password INTEGER DEFAULT 1
        )
    ''')
    
    # Таблица проектов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            display_name TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            description TEXT
        )
    ''')
    
    # Таблица доступов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            project_name TEXT NOT NULL,
            has_access INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(user_id, project_name)
        )
    ''')
    
    # Добавляем проекты по умолчанию
    cursor.execute('SELECT COUNT(*) FROM projects')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO projects (name, display_name, description) 
            VALUES ('docs_packer', 'Docs Packer', 'Автоматизация обработки документов из Slack')
        ''')
        cursor.execute('''
            INSERT INTO projects (name, display_name, description, is_active) 
            VALUES ('invoice_packer', 'Invoice Packer', 'Автоматизация обработки инвойсов', 0)
        ''')
    
    conn.commit()
    conn.close()

def generate_password(length: int = 8) -> str:
    """Генерация временного пароля"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def create_user(username: str, password_hash: str, role: str = 'user', email: str = None) -> Optional[int]:
    """Создание пользователя"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO users (username, password_hash, role, email, created_at, must_change_password)
            VALUES (?, ?, ?, ?, ?, 1)
        ''', (username, password_hash, role, email, datetime.now().isoformat()))
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        return None

def get_user_by_username(username: str) -> Optional[Dict]:
    """Получение пользователя по username"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Получение пользователя по ID"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_all_users() -> List[Dict]:
    """Получение всех пользователей"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, role, email, created_at FROM users ORDER BY created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def update_password(user_id: int, password_hash: str, must_change: bool = False):
    """Обновление пароля"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE users SET password_hash = ?, must_change_password = ? WHERE id = ?
    ''', (password_hash, 1 if must_change else 0, user_id))
    conn.commit()
    conn.close()

def delete_user(user_id: int):
    """Удаление пользователя"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()

def get_user_projects(user_id: int) -> List[str]:
    """Получение списка проектов пользователя"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT project_name FROM user_projects 
        WHERE user_id = ? AND has_access = 1
    ''', (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def set_user_projects(user_id: int, projects: List[str]):
    """Установка доступов к проектам"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Удаляем старые доступы
    cursor.execute('DELETE FROM user_projects WHERE user_id = ?', (user_id,))
    
    # Добавляем новые
    for project in projects:
        cursor.execute('''
            INSERT INTO user_projects (user_id, project_name, has_access)
            VALUES (?, ?, 1)
        ''', (user_id, project))
    
    conn.commit()
    conn.close()

def get_all_projects() -> List[Dict]:
    """Получение всех проектов"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM projects WHERE is_active = 1 ORDER BY name')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# Инициализация БД при импорте
init_db()
