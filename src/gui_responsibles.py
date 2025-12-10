#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox

from config import ResponsiblesConfig, logger

class ResponsiblesWindow:
    """Окно управления маппингом ответственных"""
    
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Маппинг ответственных")
        self.window.resizable(False, False)
        
        # Создаем и размещаем элементы интерфейса
        self.setup_ui()
        
        # Загружаем список ответственных
        self.load_responsibles()
        
        # Центрируем окно
        self.center_window()
    
    def setup_ui(self):
        """Создает элементы интерфейса"""
        # Основной фрейм
        frame = ttk.Frame(self.window, padding="10")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Поля ввода
        input_frame = ttk.Frame(frame)
        input_frame.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))
        
        ttk.Label(input_frame, text="ID в Slack:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.slack_id_entry = ttk.Entry(input_frame, width=30)
        self.slack_id_entry.grid(row=0, column=1, padx=5)
        # Добавляем поддержку стандартных сочетаний клавиш и контекстного меню
        self.slack_id_entry.bind('<Control-v>', lambda e: self.paste(e, self.slack_id_entry))
        self.slack_id_entry.bind('<Control-a>', lambda e: self.select_all(e, self.slack_id_entry))
        self.slack_id_entry.bind('<Control-c>', lambda e: self.copy(e, self.slack_id_entry))
        self.slack_id_entry.bind('<Control-x>', lambda e: self.cut(e, self.slack_id_entry))
        self.slack_id_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, self.slack_id_entry))
        
        ttk.Label(input_frame, text="Отображаемое имя:").grid(row=1, column=0, padx=5, sticky=tk.W)
        self.display_name_entry = ttk.Entry(input_frame, width=30)
        self.display_name_entry.grid(row=1, column=1, padx=5)
        # Добавляем поддержку стандартных сочетаний клавиш и контекстного меню
        self.display_name_entry.bind('<Control-v>', lambda e: self.paste(e, self.display_name_entry))
        self.display_name_entry.bind('<Control-a>', lambda e: self.select_all(e, self.display_name_entry))
        self.display_name_entry.bind('<Control-c>', lambda e: self.copy(e, self.display_name_entry))
        self.display_name_entry.bind('<Control-x>', lambda e: self.cut(e, self.display_name_entry))
        self.display_name_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, self.display_name_entry))
        
        # Кнопки
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))
        
        ttk.Button(
            button_frame,
            text="Добавить",
            command=self.add_responsible,
            width=15
        ).grid(row=0, column=0, padx=5)
        
        ttk.Button(
            button_frame,
            text="Удалить",
            command=self.remove_responsible,
            width=15
        ).grid(row=0, column=1, padx=5)
        
        # Список ответственных
        self.tree = ttk.Treeview(
            frame,
            columns=('slack_id', 'display_name'),
            show='headings',
            height=10
        )
        
        self.tree.heading('slack_id', text='ID в Slack')
        self.tree.heading('display_name', text='Отображаемое имя')
        
        self.tree.column('slack_id', width=150)
        self.tree.column('display_name', width=150)
        
        self.tree.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=2, column=2, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Привязываем обработчик выбора
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
    
    def load_responsibles(self):
        """Загружает список ответственных"""
        # Очищаем текущий список
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Загружаем ответственных
        responsibles = ResponsiblesConfig.load_responsibles()
        for slack_id, display_name in responsibles.items():
            self.tree.insert('', tk.END, values=(slack_id, display_name))
    
    def add_responsible(self):
        """Добавляет нового ответственного"""
        slack_id = self.slack_id_entry.get().strip()
        display_name = self.display_name_entry.get().strip()
        
        if not slack_id or not display_name:
            messagebox.showwarning(
                "Предупреждение",
                "Заполните все поля"
            )
            return
        
        if ResponsiblesConfig.add_responsible(slack_id, display_name):
            self.load_responsibles()
            self.slack_id_entry.delete(0, tk.END)
            self.display_name_entry.delete(0, tk.END)
        else:
            messagebox.showerror(
                "Ошибка",
                "Не удалось добавить ответственного"
            )
    
    def remove_responsible(self):
        """Удаляет выбранного ответственного"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(
                "Предупреждение",
                "Выберите ответственного для удаления"
            )
            return
        
        item = self.tree.item(selection[0])
        slack_id = item['values'][0]
        
        if messagebox.askyesno(
            "Подтверждение",
            f"Удалить маппинг для {slack_id}?"
        ):
            if ResponsiblesConfig.remove_responsible(slack_id):
                self.load_responsibles()
            else:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось удалить ответственного"
                )
    
    def on_select(self, event):
        """Обрабатывает выбор элемента в списке"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            self.slack_id_entry.delete(0, tk.END)
            self.slack_id_entry.insert(0, item['values'][0])
            self.display_name_entry.delete(0, tk.END)
            self.display_name_entry.insert(0, item['values'][1])
    
    def paste(self, event, entry):
        """Вставка текста"""
        try:
            entry.event_generate("<<Paste>>")
        except:
            pass
        return "break"
        
    def select_all(self, event, entry):
        """Выделение всего текста"""
        entry.select_range(0, tk.END)
        return "break"
        
    def copy(self, event, entry):
        """Копирование текста"""
        try:
            entry.event_generate("<<Copy>>")
        except:
            pass
        return "break"
        
    def cut(self, event, entry):
        """Вырезание текста"""
        try:
            entry.event_generate("<<Cut>>")
        except:
            pass
        return "break"
        
    def show_context_menu(self, event, entry):
        """Показывает контекстное меню"""
        menu = tk.Menu(self.window, tearoff=0)
        menu.add_command(label="Вырезать", command=lambda: entry.event_generate("<<Cut>>"))
        menu.add_command(label="Копировать", command=lambda: entry.event_generate("<<Copy>>"))
        menu.add_command(label="Вставить", command=lambda: entry.event_generate("<<Paste>>"))
        menu.add_separator()
        menu.add_command(label="Выделить всё", command=lambda: entry.select_range(0, tk.END))
        
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def center_window(self):
        """Центрирует окно"""
        self.window.update_idletasks()
        width = self.window.winfo_reqwidth() + 20
        height = self.window.winfo_reqheight() + 20
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
