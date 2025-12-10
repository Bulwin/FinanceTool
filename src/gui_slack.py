#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox

from config import SlackConfig
from gui_responsibles import ResponsiblesWindow

class SlackSettingsDialog:
    """Диалог настройки Slack"""
    
    def __init__(self, parent):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Настройки Slack")
        self.dialog.grab_set()  # Делаем окно модальным
        self.dialog.resizable(False, False)
        
        self.result = None
        self.setup_ui()
        self.center_window()
        self.load_settings()

    def setup_ui(self):
        """Настраивает элементы интерфейса"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.grid(row=0, column=0)
        
        # Bot Token
        ttk.Label(frame, text="Bot Token:").grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        self.token_var = tk.StringVar()
        token_entry = ttk.Entry(frame, textvariable=self.token_var, width=35)
        token_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))
        # Добавляем поддержку стандартных сочетаний клавиш и контекстного меню
        token_entry.bind('<Control-v>', lambda e: self.paste(e, token_entry))
        token_entry.bind('<Control-a>', lambda e: self.select_all(e, token_entry))
        token_entry.bind('<Control-c>', lambda e: self.copy(e, token_entry))
        token_entry.bind('<Control-x>', lambda e: self.cut(e, token_entry))
        token_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, token_entry))
        
        # Channel ID
        ttk.Label(frame, text="Channel ID:").grid(row=1, column=0, sticky=tk.W, pady=(0, 10))
        self.channel_var = tk.StringVar()
        channel_entry = ttk.Entry(frame, textvariable=self.channel_var, width=35)
        channel_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))
        # Добавляем поддержку стандартных сочетаний клавиш и контекстного меню
        channel_entry.bind('<Control-v>', lambda e: self.paste(e, channel_entry))
        channel_entry.bind('<Control-a>', lambda e: self.select_all(e, channel_entry))
        channel_entry.bind('<Control-c>', lambda e: self.copy(e, channel_entry))
        channel_entry.bind('<Control-x>', lambda e: self.cut(e, channel_entry))
        channel_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, channel_entry))
        
        # Team Domain
        ttk.Label(frame, text="Team Domain:").grid(row=2, column=0, sticky=tk.W, pady=(0, 10))
        self.domain_var = tk.StringVar()
        domain_entry = ttk.Entry(frame, textvariable=self.domain_var, width=35)
        domain_entry.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))
        # Добавляем поддержку стандартных сочетаний клавиш и контекстного меню
        domain_entry.bind('<Control-v>', lambda e: self.paste(e, domain_entry))
        domain_entry.bind('<Control-a>', lambda e: self.select_all(e, domain_entry))
        domain_entry.bind('<Control-c>', lambda e: self.copy(e, domain_entry))
        domain_entry.bind('<Control-x>', lambda e: self.cut(e, domain_entry))
        domain_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, domain_entry))
        
        # Разделитель
        ttk.Separator(frame, orient='horizontal').grid(row=3, column=0, columnspan=2, sticky='ew', pady=10)
        
        # Автоматическая проверка и реакции
        check_frame = ttk.Frame(frame)
        check_frame.grid(row=4, column=0, columnspan=2, sticky='w', pady=(0, 10))
        
        self.auto_check_var = tk.BooleanVar()
        ttk.Checkbutton(
            check_frame,
            text="Автоматическая проверка",
            variable=self.auto_check_var,
            command=self.toggle_interval
        ).pack(side=tk.LEFT, padx=(0, 20))

        self.reactions_var = tk.BooleanVar()
        ttk.Checkbutton(
            check_frame,
            text="Учитывать реакции-галочки",
            variable=self.reactions_var
        ).pack(side=tk.LEFT)
        
        # Интервал проверки
        interval_frame = ttk.Frame(frame)
        interval_frame.grid(row=5, column=0, columnspan=2, sticky='w', pady=(0, 10))
        
        ttk.Label(interval_frame, text="Интервал (сек):").pack(side=tk.LEFT)
        self.interval_var = tk.StringVar()
        self.interval_entry = ttk.Entry(interval_frame, textvariable=self.interval_var, width=10)
        self.interval_entry.pack(side=tk.LEFT, padx=(10, 0))
        
        # Кнопка маппинга ответственных
        ttk.Button(
            frame,
            text="Маппинг ответственных",
            command=self.show_responsibles,
            width=25
        ).grid(row=6, column=0, columnspan=2, pady=(10, 0))
        
        # Кнопки
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(button_frame, text="Сохранить", command=self.save, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=self.cancel, width=15).pack(side=tk.LEFT, padx=5)

    def show_responsibles(self):
        """Показывает окно маппинга ответственных"""
        ResponsiblesWindow(self.dialog)

    def center_window(self):
        """Центрирует окно"""
        self.dialog.update_idletasks()
        self.dialog.pack_slaves()
        width = self.dialog.winfo_reqwidth() + 40
        height = self.dialog.winfo_reqheight() + 40
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def load_settings(self):
        """Загружает текущие настройки"""
        config = SlackConfig.get_config()
        self.token_var.set(config.get('bot_token', ''))
        self.channel_var.set(config.get('channel', ''))
        self.domain_var.set(config.get('team_domain', 'app'))
        self.auto_check_var.set(config.get('auto_check', False))
        self.reactions_var.set(config.get('check_reactions', False))
        self.interval_var.set(str(config.get('check_interval', 60)))
        self.toggle_interval()
        
    def toggle_interval(self):
        """Включает/выключает поле интервала"""
        if self.auto_check_var.get():
            self.interval_entry.config(state='normal')
        else:
            self.interval_entry.config(state='disabled')

    def save(self):
        """Сохраняет настройки"""
        token = self.token_var.get().strip()
        channel = self.channel_var.get().strip()
        domain = self.domain_var.get().strip()
        
        if not token or not channel or not domain:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return
            
        try:
            interval = int(self.interval_var.get())
            if interval < 30:
                messagebox.showerror("Ошибка", "Интервал должен быть не менее 30 секунд")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Интервал должен быть числом")
            return
        
        config = SlackConfig.get_config()
        config['bot_token'] = token
        config['channel'] = channel
        config['team_domain'] = domain
        config['auto_check'] = self.auto_check_var.get()
        config['check_reactions'] = self.reactions_var.get()
        config['check_interval'] = interval
        
        if SlackConfig.save_config(config):
            self.result = True
            self.dialog.destroy()
        else:
            messagebox.showerror("Ошибка", "Не удалось сохранить настройки")

    def cancel(self):
        """Отменяет редактирование"""
        self.dialog.destroy()
        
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
        menu = tk.Menu(self.dialog, tearoff=0)
        menu.add_command(label="Вырезать", command=lambda: entry.event_generate("<<Cut>>"))
        menu.add_command(label="Копировать", command=lambda: entry.event_generate("<<Copy>>"))
        menu.add_command(label="Вставить", command=lambda: entry.event_generate("<<Paste>>"))
        menu.add_separator()
        menu.add_command(label="Выделить всё", command=lambda: entry.select_range(0, tk.END))
        
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
