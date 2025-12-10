#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox

from config import CompanyConfig

class CompanyDialog:
    """Диалог добавления/редактирования компании"""
    
    def __init__(self, parent, company_name: str = "", folder_id: str = ""):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Компания")
        self.dialog.grab_set()  # Делаем окно модальным
        self.dialog.resizable(False, False)
        
        self.result = None
        self.setup_ui(company_name, folder_id)
        self.center_window()

    def setup_ui(self, company_name: str, folder_id: str):
        """Настраивает элементы интерфейса"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.grid(row=0, column=0)
        
        # Название компании
        ttk.Label(frame, text="Название:").grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        self.name_var = tk.StringVar(value=company_name)
        name_entry = ttk.Entry(frame, textvariable=self.name_var, width=35)
        name_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))
        # Добавляем поддержку стандартных сочетаний клавиш
        name_entry.bind('<Control-v>', lambda e: self.paste(e, name_entry))
        name_entry.bind('<Control-a>', lambda e: self.select_all(e, name_entry))
        name_entry.bind('<Control-c>', lambda e: self.copy(e, name_entry))
        name_entry.bind('<Control-x>', lambda e: self.cut(e, name_entry))
        # Добавляем поддержку контекстного меню
        name_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, name_entry))
        
        # ID папки Google Drive
        ttk.Label(frame, text="ID папки:").grid(row=1, column=0, sticky=tk.W, pady=(0, 10))
        self.folder_var = tk.StringVar(value=folder_id)
        folder_entry = ttk.Entry(frame, textvariable=self.folder_var, width=35)
        folder_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))
        # Добавляем поддержку стандартных сочетаний клавиш
        folder_entry.bind('<Control-v>', lambda e: self.paste(e, folder_entry))
        folder_entry.bind('<Control-a>', lambda e: self.select_all(e, folder_entry))
        folder_entry.bind('<Control-c>', lambda e: self.copy(e, folder_entry))
        folder_entry.bind('<Control-x>', lambda e: self.cut(e, folder_entry))
        # Добавляем поддержку контекстного меню
        folder_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, folder_entry))
        
        # Кнопки
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(button_frame, text="Сохранить", command=self.save, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=self.cancel, width=15).pack(side=tk.LEFT, padx=5)

    def center_window(self):
        """Центрирует окно"""
        self.dialog.update_idletasks()
        self.dialog.pack_slaves()
        width = self.dialog.winfo_reqwidth() + 40
        height = self.dialog.winfo_reqheight() + 40
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')

    def save(self):
        """Сохраняет данные компании"""
        name = self.name_var.get().strip()
        folder = self.folder_var.get().strip()
        
        if not name or not folder:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return
        
        self.result = (name, folder)
        self.dialog.destroy()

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

class CompaniesWindow:
    """Окно управления компаниями"""
    
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Управление компаниями")
        self.window.resizable(False, False)
        
        self.setup_ui()
        self.center_window()
        self.load_companies()
        
        # Добавляем обработчик закрытия окна
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
    def on_close(self):
        """Обработчик закрытия окна"""
        self.window.destroy()

    def setup_ui(self):
        """Настраивает элементы интерфейса"""
        frame = ttk.Frame(self.window, padding="20")
        frame.grid(row=0, column=0)
        
        # Список компаний
        companies_frame = ttk.LabelFrame(frame, text="Компании", padding="10", width=350)
        companies_frame.grid(row=0, column=0, pady=(0, 10))
        companies_frame.grid_propagate(False)
        
        self.companies_list = tk.Listbox(companies_frame, height=10, width=45)
        self.companies_list.pack(side=tk.LEFT, fill=tk.Y)
        
        scrollbar = ttk.Scrollbar(companies_frame, orient=tk.VERTICAL, command=self.companies_list.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.companies_list.configure(yscrollcommand=scrollbar.set)
        
        # Кнопки управления
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=1, column=0)
        
        ttk.Button(button_frame, text="Добавить", command=self.add_company, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Изменить", command=self.edit_company, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Удалить", command=self.delete_company, width=15).pack(side=tk.LEFT, padx=5)

    def center_window(self):
        """Центрирует окно"""
        self.window.update_idletasks()
        self.window.pack_slaves()
        width = self.window.winfo_reqwidth() + 40
        height = self.window.winfo_reqheight() + 40
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')

    def load_companies(self):
        """Загружает список компаний"""
        self.companies_list.delete(0, tk.END)
        companies = CompanyConfig.load_companies()
        for company in companies:
            self.companies_list.insert(tk.END, company)

    def add_company(self):
        """Добавляет новую компанию"""
        dialog = CompanyDialog(self.window)
        self.window.wait_window(dialog.dialog)
        
        if dialog.result:
            name, folder = dialog.result
            if CompanyConfig.add_company(name, folder):
                self.load_companies()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить компанию")

    def edit_company(self):
        """Редактирует выбранную компанию"""
        selection = self.companies_list.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите компанию")
            return
        
        company_name = self.companies_list.get(selection[0])
        companies = CompanyConfig.load_companies()
        folder_id = companies.get(company_name, "")
        
        dialog = CompanyDialog(self.window, company_name, folder_id)
        self.window.wait_window(dialog.dialog)
        
        if dialog.result:
            name, folder = dialog.result
            if name != company_name:
                CompanyConfig.remove_company(company_name)
            if CompanyConfig.add_company(name, folder):
                self.load_companies()
            else:
                messagebox.showerror("Ошибка", "Не удалось изменить компанию")

    def delete_company(self):
        """Удаляет выбранную компанию"""
        selection = self.companies_list.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите компанию")
            return
        
        company_name = self.companies_list.get(selection[0])
        if messagebox.askyesno("Подтверждение", f"Удалить компанию {company_name}?"):
            if CompanyConfig.remove_company(company_name):
                self.load_companies()
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить компанию")
