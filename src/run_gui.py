#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import tkinter as tk
from gui import MainWindow
from config import setup_logging, logger

def main():
    """Запуск приложения"""
    try:
        # Инициализируем логирование
        setup_logging()
        logger.info("Запуск приложения...")
        
        # Проверяем наличие необходимых директорий
        required_dirs = ['logs']
        for dir_name in required_dirs:
            dir_path = os.path.join(os.path.dirname(__file__), '..', dir_name)
            os.makedirs(dir_path, exist_ok=True)
            logger.debug(f"Проверена директория {dir_path}")
        
        # Создаем главное окно
        root = tk.Tk()
        app = MainWindow(root)
        logger.info("Приложение запущено")
        
        # Запускаем главный цикл
        root.mainloop()
        
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        logger.exception(e)
        sys.exit(1)

if __name__ == '__main__':
    main()
