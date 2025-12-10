#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

from config import TasksConfig, SlackConfig, ResponsiblesConfig
from main import DocsProcessor
from slack_bot import SlackBot

class TasksWindow:
    """Окно для работы с задачами"""
    
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Задачи")
        self.window.resizable(False, False)
        
        self.processor = None
        self.slack_bot = SlackBot()
        self.setup_ui()
        self.center_window()
        self.load_tasks()
        
        # Добавляем обработчик закрытия окна
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Запускаем автоматическое обновление
        self.start_auto_refresh()
        
    def start_auto_refresh(self):
        """Запускает автоматическое обновление списка задач"""
        self.load_tasks()
        # Обновляем каждые 30 секунд
        self.window.after(30000, self.start_auto_refresh)
        
    def on_close(self):
        """Обработчик закрытия окна"""
        if self.processor:
            self.processor = None
        self.window.destroy()

    def setup_ui(self):
        """Настраивает элементы интерфейса"""
        frame = ttk.Frame(self.window, padding="20")
        frame.grid(row=0, column=0)
        
        # Фильтр
        filter_frame = ttk.Frame(frame)
        filter_frame.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        self.show_completed_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            filter_frame,
            text="Показать завершенные",
            variable=self.show_completed_var,
            command=self.load_tasks
        ).pack(side=tk.LEFT)
        
        # Таблица задач
        table_frame = ttk.Frame(frame, width=660, height=300)
        table_frame.grid(row=1, column=0, pady=(0, 10))
        table_frame.grid_propagate(False)
        
        self.tree = ttk.Treeview(
            table_frame,
            columns=('company', 'contractor', 'period', 'responsible', 'status', 'thread_link'),
            show='headings',
            height=12
        )
        
        # Настройка колонок
        self.tree.heading('company', text='Компания')
        self.tree.heading('contractor', text='Контрагент')
        self.tree.heading('period', text='Период')
        self.tree.heading('responsible', text='Ответственный')
        self.tree.heading('status', text='Статус')
        self.tree.heading('thread_link', text='Ссылка')
        
        self.tree.column('company', width=120)
        self.tree.column('contractor', width=120)
        self.tree.column('period', width=80)
        self.tree.column('responsible', width=120)
        self.tree.column('status', width=100)
        self.tree.column('thread_link', width=80)
        
        self.tree.pack(side=tk.LEFT)
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Кнопки действий
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=2, column=0)
        
        # Создаем стиль для кнопки напоминания
        style = ttk.Style()
        style.configure('Reminder.TButton', background='white')
        
        self.reminder_button = ttk.Button(
            button_frame,
            text="Напомнить",
            command=self.send_reminder,
            width=15,
            style='Reminder.TButton'
        )
        self.reminder_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Готово",
            command=self.mark_completed,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Обновить",
            command=self.load_tasks,
            width=15
        ).pack(side=tk.LEFT, padx=5)

    def center_window(self):
        """Центрирует окно"""
        self.window.update_idletasks()
        self.window.pack_slaves()
        width = self.window.winfo_reqwidth() + 40
        height = self.window.winfo_reqheight() + 40
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')

    def load_tasks(self):
        """Загружает список задач"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Получаем задачи из локального хранилища
        tasks = TasksConfig.get_tasks(self.show_completed_var.get())
        
        # Загружаем маппинг ответственных
        responsibles = ResponsiblesConfig.load_responsibles()
        
        # Создаем стили для разных статусов
        self.tree.tag_configure('completed', foreground='green')
        self.tree.tag_configure('in_progress', foreground='blue')
        self.tree.tag_configure('error', foreground='red')
        self.tree.tag_configure('link', foreground='blue')
        
        # Добавляем задачи в таблицу
        for task in tasks:
            # Создаем ссылку на тред
            thread_link = "Открыть"
            
            # Определяем тег для статуса
            status = task.get('status', 'В работе')
            tags = [task['thread_id']]
            
            if status == 'Завершена':
                tags.append('completed')
            elif status == 'В работе':
                tags.append('in_progress')
            elif status.startswith('Ошибка'):
                tags.append('error')
            
            # Получаем ответственного
            responsible_id = task.get('responsible')
            # Используем маппинг если есть
            responsible = responsibles.get(responsible_id, responsible_id) if responsible_id else 'Не указан'
            
            item_id = self.tree.insert('', 'end', values=(
                task['company'],
                task['contractor'],
                task['period'],
                responsible,
                status,
                thread_link
            ), tags=tags)
            
            # Применяем стиль ссылки к последней колонке
            self.tree.bind('<Motion>', self.on_motion)
            self.tree.bind('<Button-1>', self.on_click)
            
    def on_motion(self, event):
        """Обработчик движения мыши"""
        region = self.tree.identify("region", event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column == "#6":  # Колонка со ссылкой
                self.tree.config(cursor="hand2")
            else:
                self.tree.config(cursor="")
        else:
            self.tree.config(cursor="")
            
    def on_click(self, event):
        """Обработчик клика"""
        region = self.tree.identify("region", event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column == "#6":  # Колонка со ссылкой
                item = self.tree.identify("item", event.x, event.y)
                if item:
                    thread_id = self.tree.item(item)['tags'][0]
                    slack_config = SlackConfig.get_config()
                    # Формируем URL без лишних параметров
                    url = f"https://{slack_config['team_domain']}.slack.com/archives/{slack_config['channel']}/p{thread_id}"
                    webbrowser.open(url)

    def send_reminder(self):
        """Отправляет напоминание ответственному"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите задачу")
            return
        
        item = selection[0]
        item_data = self.tree.item(item)
        thread_id = str(item_data['tags'][0]) if item_data.get('tags') else None
        if not thread_id:
            messagebox.showerror("Ошибка", "Не удалось получить ID треда")
            return
            
        values = item_data['values']
        company = values[0]
        contractor = values[1]
        period = values[2]
        responsible = values[3]
        
        if responsible == 'Не указан':
            messagebox.showwarning("Предупреждение", "Не указан ответственный")
            return
        
        try:
            if not self.processor:
                try:
                    self.processor = DocsProcessor()
                except FileNotFoundError as e:
                    messagebox.showerror("Ошибка Google Drive", str(e))
                    return
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Не удалось инициализировать Google Drive: {str(e)}")
                    return
            
            # Получаем ID пользователя из tasks.json
            tasks = TasksConfig.get_tasks()
            task = next((t for t in tasks if t['thread_id'] == thread_id), None)
            if not task:
                messagebox.showerror("Ошибка", "Не удалось найти задачу")
                return
                
            user_id = task.get('responsible')
            if not user_id:
                messagebox.showerror("Ошибка", "Не удалось получить ID пользователя")
                return
            
            # Формируем текст напоминания с ID пользователя
            reminder_text = f"<@{user_id}>\nНапоминание: необходимо предоставить документы"
            
            if self.processor.send_reminder(thread_id, user_id, reminder_text):
                messagebox.showinfo("Успех", "Напоминание отправлено")
                # Изменяем цвет кнопки
                for widget in self.window.winfo_children():
                    if isinstance(widget, ttk.Frame):
                        for child in widget.winfo_children():
                            if isinstance(child, ttk.Frame):
                                for button in child.winfo_children():
                                    if isinstance(button, ttk.Button) and button['text'] == "Напомнить":
                                        style = ttk.Style()
                                        style.configure('Reminder.TButton', background='green')
                                        button.configure(style='Reminder.TButton')
            else:
                messagebox.showerror("Ошибка", "Не удалось отправить напоминание")
        except FileNotFoundError:
            messagebox.showerror("Ошибка", "Отсутствует файл credentials.json для доступа к Google Drive")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось отправить напоминание: {str(e)}")

    def mark_completed(self):
        """Отмечает задачу как завершенную"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите задачу")
            return
        
        item = selection[0]
        item_data = self.tree.item(item)
        thread_id = str(item_data['tags'][0]) if item_data.get('tags') else None
        if not thread_id:
            messagebox.showerror("Ошибка", "Не удалось получить ID треда")
            return
        
        if TasksConfig.update_task_status(thread_id, 'Завершена'):
            if not self.show_completed_var.get():
                self.tree.delete(item)
            else:
                self.tree.set(item, 'status', 'Завершена')
                # Обновляем стиль для завершенной задачи
                current_tags = list(self.tree.item(item)['tags'])
                current_tags = [tag for tag in current_tags if tag not in ['in_progress', 'error']]
                if 'completed' not in current_tags:
                    current_tags.append('completed')
                self.tree.item(item, tags=current_tags)
            messagebox.showinfo("Успех", "Задача отмечена как завершенная")
        else:
            messagebox.showerror("Ошибка", "Не удалось обновить статус задачи")
