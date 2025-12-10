#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox

from config import DocumentsConfig

class DocumentDialog:
    """Диалог добавления/редактирования маппинга документов"""
    
    def __init__(self, parent, doc_name: str = "", mapped_name: str = ""):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Маппинг документа")
        self.dialog.grab_set()  # Делаем окно модальным
        self.dialog.resizable(False, False)
        
        self.result = None
        self.setup_ui(doc_name, mapped_name)
        self.center_window()

    def setup_ui(self, doc_name: str, mapped_name: str):
        """Настраивает элементы интерфейса"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.grid(row=0, column=0)
        
        # Название в сообщении
        ttk.Label(frame, text="В сообщении:").grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        self.name_var = tk.StringVar(value=doc_name)
        name_entry = ttk.Entry(frame, textvariable=self.name_var, width=35)
        name_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))
        # Добавляем поддержку стандартных сочетаний клавиш
        name_entry.bind('<Control-v>', lambda e: self.paste(e, name_entry))
        name_entry.bind('<Control-a>', lambda e: self.select_all(e, name_entry))
        name_entry.bind('<Control-c>', lambda e: self.copy(e, name_entry))
        name_entry.bind('<Control-x>', lambda e: self.cut(e, name_entry))
        # Добавляем поддержку контекстного меню
        name_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, name_entry))
        
        # Название в файле
        ttk.Label(frame, text="В файле:").grid(row=1, column=0, sticky=tk.W, pady=(0, 10))
        self.mapped_var = tk.StringVar(value=mapped_name)
        mapped_entry = ttk.Entry(frame, textvariable=self.mapped_var, width=35)
        mapped_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))
        # Добавляем поддержку стандартных сочетаний клавиш
        mapped_entry.bind('<Control-v>', lambda e: self.paste(e, mapped_entry))
        mapped_entry.bind('<Control-a>', lambda e: self.select_all(e, mapped_entry))
        mapped_entry.bind('<Control-c>', lambda e: self.copy(e, mapped_entry))
        mapped_entry.bind('<Control-x>', lambda e: self.cut(e, mapped_entry))
        # Добавляем поддержку контекстного меню
        mapped_entry.bind('<Button-3>', lambda e: self.show_context_menu(e, mapped_entry))
        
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
        """Сохраняет данные маппинга"""
        name = self.name_var.get().strip()
        mapped = self.mapped_var.get().strip()
        
        if not name or not mapped:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return
        
        self.result = (name, mapped)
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

class DocumentsWindow:
    """Окно управления маппингом документов"""
    
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Управление документами")
        self.window.resizable(False, False)
        
        self.setup_ui()
        self.center_window()
        self.load_documents()
        
        # Добавляем обработчик закрытия окна
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
    def on_close(self):
        """Обработчик закрытия окна"""
        self.window.destroy()

    def setup_ui(self):
        """Настраивает элементы интерфейса"""
        frame = ttk.Frame(self.window, padding="20")
        frame.grid(row=0, column=0)
        
        # Список маппингов
        docs_frame = ttk.LabelFrame(frame, text="Маппинг документов", padding="10", width=350)
        docs_frame.grid(row=0, column=0, pady=(0, 10))
        docs_frame.grid_propagate(False)
        
        self.docs_list = tk.Listbox(docs_frame, height=10, width=45)
        self.docs_list.pack(side=tk.LEFT, fill=tk.Y)
        
        scrollbar = ttk.Scrollbar(docs_frame, orient=tk.VERTICAL, command=self.docs_list.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.docs_list.configure(yscrollcommand=scrollbar.set)
        
        # Кнопки управления
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=1, column=0)
        
        ttk.Button(button_frame, text="Добавить", command=self.add_document, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Изменить", command=self.edit_document, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Удалить", command=self.delete_document, width=15).pack(side=tk.LEFT, padx=5)

    def center_window(self):
        """Центрирует окно"""
        self.window.update_idletasks()
        self.window.pack_slaves()
        width = self.window.winfo_reqwidth() + 40
        height = self.window.winfo_reqheight() + 40
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')

    def load_documents(self):
        """Загружает список маппингов"""
        self.docs_list.delete(0, tk.END)
        documents = DocumentsConfig.load_documents()
        for doc_name, mapped_name in documents.items():
            self.docs_list.insert(tk.END, f"{doc_name} → {mapped_name}")

    def add_document(self):
        """Добавляет новый маппинг"""
        dialog = DocumentDialog(self.window)
        self.window.wait_window(dialog.dialog)
        
        if dialog.result:
            name, mapped = dialog.result
            if DocumentsConfig.add_document(name, mapped):
                self.load_documents()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить маппинг")

    def edit_document(self):
        """Редактирует выбранный маппинг"""
        selection = self.docs_list.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите маппинг")
            return
        
        item = self.docs_list.get(selection[0])
        doc_name, mapped_name = item.split(" → ")
        
        dialog = DocumentDialog(self.window, doc_name, mapped_name)
        self.window.wait_window(dialog.dialog)
        
        if dialog.result:
            name, mapped = dialog.result
            if name != doc_name:
                DocumentsConfig.remove_document(doc_name)
            if DocumentsConfig.add_document(name, mapped):
                self.load_documents()
            else:
                messagebox.showerror("Ошибка", "Не удалось изменить маппинг")

    def delete_document(self):
        """Удаляет выбранный маппинг"""
        selection = self.docs_list.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите маппинг")
            return
        
        item = self.docs_list.get(selection[0])
        doc_name = item.split(" → ")[0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить маппинг для '{doc_name}'?"):
            if DocumentsConfig.remove_document(doc_name):
                self.load_documents()
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить маппинг")
