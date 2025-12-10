#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from queue import Queue

from config import CompanyConfig, SlackConfig, TasksConfig, DocumentsConfig, logger, setup_logging
from main import DocsProcessor
from gui_tasks import TasksWindow
from gui_companies import CompaniesWindow
from gui_documents import DocumentsWindow
from gui_slack import SlackSettingsDialog

class MainWindow:
    """Главное окно приложения"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Docs Packer")
        self.root.resizable(False, False)
        
        self.processor = None
        self.companies_window = None
        self.documents_window = None
        self.tasks_window = None
        self.bot_running = False
        self.check_scheduled = False  # Флаг для отслеживания запланированной проверки
        
        self.setup_ui()
        self.center_window()

    def setup_ui(self):
        """Настраивает элементы интерфейса"""
        # Настройка колонок
        self.root.columnconfigure(0, weight=1)
        
        # Основной фрейм
        frame = ttk.Frame(self.root, padding="15")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        frame.columnconfigure(0, weight=1)
        
        # Кнопки действий
        action_buttons = ttk.Frame(frame)
        action_buttons.grid(row=0, column=0, pady=(0, 5), sticky=(tk.W, tk.E))
        
        # Равномерное распределение кнопок
        for i in range(5):
            action_buttons.columnconfigure(i, weight=1)
        
        ttk.Button(
            action_buttons,
            text="Компании",
            command=self.show_companies,
            width=12
        ).grid(row=0, column=0, padx=5, sticky='ew')
        
        ttk.Button(
            action_buttons,
            text="Документы",
            command=self.show_documents,
            width=12
        ).grid(row=0, column=1, padx=5, sticky='ew')
        
        ttk.Button(
            action_buttons,
            text="Задачи",
            command=self.show_tasks,
            width=12
        ).grid(row=0, column=2, padx=5, sticky='ew')
        
        ttk.Button(
            action_buttons,
            text="Настройки",
            command=self.show_slack_settings,
            width=12
        ).grid(row=0, column=3, padx=5, sticky='ew')
        
        ttk.Button(
            action_buttons,
            text="Сброс",
            command=self.reset_threads,
            width=12
        ).grid(row=0, column=4, padx=5, sticky='ew')
        
        # Статус и кнопка запуска
        status_frame = ttk.Frame(frame)
        status_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        status_frame.columnconfigure(0, weight=1)
        
        # Поле для статуса
        self.status_text = tk.Text(status_frame, height=3, wrap=tk.WORD, width=45)
        self.status_text.grid(row=0, column=0, pady=(0, 10), sticky=(tk.W, tk.E))
        # Разрешаем выделение текста даже в DISABLED состоянии
        self.status_text.bind("<Control-c>", self.copy_status)
        self.status_text.bind("<Control-a>", self.select_all_status)
        self.status_text.config(state=tk.DISABLED)
        
        # Пустой фрейм для отступа
        spacer = ttk.Frame(status_frame, height=20)
        spacer.grid(row=1, column=0)
        spacer.grid_propagate(False)  # Важно для сохранения высоты
        
        # Кнопка Старт/Стоп
        self.start_button = ttk.Button(
            status_frame,
            text="Старт",
            command=self.toggle_bot,
            style='Action.TButton'
        )
        self.start_button.grid(row=2, column=0, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Создаем стиль для кнопки
        style = ttk.Style()
        style.configure('Action.TButton', font=('Segoe UI', 11, 'bold'), padding=8)

    def center_window(self):
        """Центрирует окно"""
        self.root.update_idletasks()
        self.root.pack_slaves()
        width = self.root.winfo_reqwidth() + 40
        height = self.root.winfo_reqheight() + 40
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def show_companies(self):
        """Показывает окно управления компаниями"""
        if self.companies_window is None or not self.companies_window.window.winfo_exists():
            self.companies_window = CompaniesWindow(self.root)
        else:
            self.companies_window.window.lift()

    def show_documents(self):
        """Показывает окно управления маппингом документов"""
        if self.documents_window is None or not self.documents_window.window.winfo_exists():
            self.documents_window = DocumentsWindow(self.root)
        else:
            self.documents_window.window.lift()

    def show_tasks(self):
        """Показывает окно с задачами"""
        if self.tasks_window is None or not self.tasks_window.window.winfo_exists():
            self.tasks_window = TasksWindow(self.root)
        else:
            self.tasks_window.window.lift()

    def update_status(self, message: str):
        """Обновляет текст статуса"""
        self.status_text.config(state=tk.NORMAL)
        self.status_text.delete(1.0, tk.END)
        self.status_text.insert(tk.END, message)
        self.status_text.config(state=tk.DISABLED)
        self.root.update()

    def toggle_bot(self):
        """Запускает или останавливает бота"""
        if not self.bot_running:
            try:
                # Проверяем наличие токена и канала Slack
                slack_config = SlackConfig.get_config()
                if not slack_config.get('bot_token') or not slack_config.get('channel'):
                    if messagebox.askyesno(
                        "Настройка Slack",
                        "Не указаны настройки Slack бота.\n\nОткрыть окно настроек?",
                        icon='warning'
                    ):
                        self.show_slack_settings()
                    return
                
                if not self.processor:
                    try:
                        self.processor = DocsProcessor()
                    except FileNotFoundError as e:
                        messagebox.showerror("Ошибка Google Drive", str(e))
                        return
                    except Exception as e:
                        messagebox.showerror("Ошибка", f"Не удалось инициализировать Google Drive: {str(e)}")
                        return
                
                self.bot_running = True
                self.start_button.config(text="Стоп")
                
                # Проверяем настройки автоматической проверки
                if slack_config.get('auto_check', False):
                    self.update_status("Бот запущен (автоматическая проверка включена)")
                else:
                    self.update_status("Бот запущен (автоматическая проверка отключена)")
                    
                # Запускаем первую проверку
                self.check_threads()
                    
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось запустить бота: {str(e)}")
                return
            
        else:
            self.bot_running = False
            self.check_scheduled = False  # Сбрасываем флаг запланированной проверки
            self.start_button.config(text="Старт")
            self.update_status("Бот остановлен")

    def check_threads(self):
        """Проверяет новые треды"""
        if not self.bot_running:
            return
        
        try:
            # Проверяем настройки автоматической проверки
            slack_config = SlackConfig.get_config()
            auto_check = slack_config.get('auto_check', False)
            
            self.update_status("Проверяем новые сообщения в Slack...")
            threads = self.processor.process_threads()
            
            # Обновляем статус
            self.update_check_status(threads)
                
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Ошибка при обработке: {error_msg}")
            self.update_status(f"Ошибка: {error_msg}\nПопробуйте перезапустить бота")
            self.bot_running = False
            self.check_scheduled = False  # Сбрасываем флаг запланированной проверки
            self.start_button.config(text="Старт")
            return
        
        if self.bot_running:
            # Планируем следующую проверку только если включена автоматическая проверка
            if auto_check and not self.check_scheduled:
                check_interval = slack_config.get('check_interval', 60) * 1000  # Конвертируем в миллисекунды
                self.check_scheduled = True  # Устанавливаем флаг запланированной проверки
                self.root.after(check_interval, self.schedule_next_check)
            else:
                # Обновляем статус и останавливаем бота
                self.update_check_status(threads)
                # Останавливаем бота если автопроверка отключена
                self.bot_running = False
                self.start_button.config(text="Старт")

    def update_check_status(self, threads):
        """Обновляет статус с информацией о проверке"""
        # Получаем статистику новых сообщений
        new_completed = len(threads) if threads else 0
        
        # Если нет новых завершенных задач, значит нет и новых сообщений
        if new_completed == 0:
            status_message = "Новых сообщений не найдено\n"
            status_message += "Завершено задач: 0\n"
            status_message += "Осталось в ожидании: 0"
        else:
            new_tasks = TasksConfig.get_tasks(include_completed=False)
            new_in_progress = len(new_tasks)
            total_new = new_completed + new_in_progress
            
            # Формируем информативное сообщение
            status_message = f"Найдено новых сообщений: {total_new}\n"
            status_message += f"Завершено задач: {new_completed}\n"
            status_message += f"Осталось в ожидании: {new_in_progress}"
        
        self.update_status(status_message)

    def schedule_next_check(self):
        """Планирует следующую проверку"""
        self.check_scheduled = False  # Сбрасываем флаг
        if self.bot_running:
            self.check_threads()  # Запускаем проверку

    def show_slack_settings(self):
        """Показывает окно настроек Slack"""
        dialog = SlackSettingsDialog(self.root)
        self.root.wait_window(dialog.dialog)
        
        if dialog.result:
            self.update_status("Настройки Slack обновлены")

    def copy_status(self, event):
        """Копирует текст статуса"""
        self.status_text.event_generate("<<Copy>>")
        return "break"
        
    def select_all_status(self, event):
        """Выделяет весь текст статуса"""
        self.status_text.tag_add(tk.SEL, "1.0", tk.END)
        return "break"

    def reset_threads(self):
        """Сбрасывает список обработанных тредов"""
        if messagebox.askyesno("Подтверждение", "Сбросить все обработанные треды?"):
            try:
                if not self.processor:
                    self.processor = DocsProcessor()
                if self.processor.reset_processed_threads():
                    messagebox.showinfo("Успех", "Список обработанных тредов сброшен")
                else:
                    messagebox.showerror("Ошибка", "Не удалось сбросить список обработанных тредов")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сбросить список обработанных тредов: {str(e)}")

def main():
    """Запуск приложения"""
    try:
        # Инициализируем логирование
        setup_logging()
        
        # Создаем главное окно
        root = tk.Tk()
        app = MainWindow(root)
        root.mainloop()
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        messagebox.showerror("Ошибка", str(e))
        sys.exit(1)

if __name__ == '__main__':
    main()
