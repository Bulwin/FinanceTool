#!/usr/bin/env python3
"""
Скрипт создания первого администратора
"""

import sys
from core.database import create_user, get_user_by_username, set_user_projects
from core.auth import get_password_hash

def main():
    print("=" * 50)
    print("Создание первого администратора")
    print("=" * 50)
    
    # Проверяем, существует ли уже админ
    existing_admin = get_user_by_username("admin")
    if existing_admin:
        print("❌ Пользователь 'admin' уже существует!")
        print(f"   Роль: {existing_admin['role']}")
        print("\nЕсли вы забыли пароль, удалите файл users.db и запустите этот скрипт снова.")
        return
    
    # Создаем администратора
    username = "admin"
    password = "admin123"  # Временный пароль
    
    print(f"\nСоздание пользователя '{username}'...")
    password_hash = get_password_hash(password)
    user_id = create_user(username, password_hash, role="admin")
    
    if user_id:
        # Даем доступ ко всем проектам
        set_user_projects(user_id, ["docs_packer", "invoice_packer"])
        
        print("✅ Администратор успешно создан!")
        print()
        print("=" * 50)
        print("ДАННЫЕ ДЛЯ ВХОДА:")
        print("=" * 50)
        print(f"Логин:    {username}")
        print(f"Пароль:   {password}")
        print("=" * 50)
        print()
        print("⚠️  ВАЖНО: Смените пароль после первого входа!")
        print()
    else:
        print("❌ Ошибка создания администратора")

if __name__ == "__main__":
    main()
