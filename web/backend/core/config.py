#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import logging
from typing import Dict, Optional, List

# Настройка логирования
def setup_logging():
    """Настраивает логирование"""
    log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, 'app.log')
    
    # Очищаем старые логи
    if os.path.exists(log_file):
        os.remove(log_file)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

logger = logging.getLogger(__name__)

class BaseConfig:
    """Базовый класс для работы с конфигурацией"""
    
    @classmethod
    def get_config_path(cls, filename: str) -> str:
        """Возвращает путь к файлу конфигурации"""
        current_dir = os.path.dirname(__file__)
        logger.info(f"Текущая директория: {current_dir}")
        # Путь к папке web (на 2 уровня вверх от core/)
        config_path = os.path.join(current_dir, '..', '..', filename)
        abs_path = os.path.abspath(config_path)
        logger.info(f"Полный путь к файлу конфигурации: {abs_path}")
        return abs_path
    
    @classmethod
    def load_config(cls, filename: str) -> dict:
        """Загружает конфигурацию из файла"""
        try:
            config_path = cls.get_config_path(filename)
            logger.info(f"Загрузка конфигурации из файла: {config_path}")
            if os.path.exists(config_path):
                logger.info(f"Файл {filename} существует")
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    logger.info(f"Загружена конфигурация: {config}")
                    return config
            else:
                logger.warning(f"Файл {filename} не найден")
            return {}
        except Exception as e:
            logger.error(f"Ошибка при загрузке конфигурации {filename}: {e}")
            return {}
    
    @classmethod
    def save_config(cls, filename: str, config: dict) -> bool:
        """Сохраняет конфигурацию в файл"""
        try:
            config_path = cls.get_config_path(filename)
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Ошибка при сохранении конфигурации {filename}: {e}")
            return False
            
    @classmethod
    def save_json(cls, filename: str, data: any) -> bool:
        """Сохраняет данные в JSON файл"""
        try:
            config_path = cls.get_config_path(filename)
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Ошибка при сохранении JSON {filename}: {e}")
            return False

class SlackConfig(BaseConfig):
    """Конфигурация Slack"""
    
    CONFIG_FILE = 'slack_config.json'
    
    @classmethod
    def get_config(cls) -> dict:
        """Возвращает конфигурацию Slack"""
        config = cls.load_config(cls.CONFIG_FILE)
        # Значения по умолчанию
        defaults = {
            'team_domain': 'app',
            'auto_check': False,  # Автоматическая проверка выключена по умолчанию
            'check_interval': 60  # Интервал проверки в секундах
        }
        # Добавляем отсутствующие значения по умолчанию
        for key, value in defaults.items():
            if key not in config:
                config[key] = value
        return config
    
    @classmethod
    def save_config(cls, config: dict) -> bool:
        """Сохраняет конфигурацию Slack"""
        return super().save_config(cls.CONFIG_FILE, config)

class CompanyConfig(BaseConfig):
    """Конфигурация компаний"""
    
    CONFIG_FILE = 'companies.json'
    
    @classmethod
    def load_companies(cls) -> Dict[str, str]:
        """Загружает список компаний"""
        return cls.load_config(cls.CONFIG_FILE)
    
    @classmethod
    def add_company(cls, name: str, folder_id: str) -> bool:
        """Добавляет компанию"""
        companies = cls.load_companies()
        companies[name] = folder_id
        return cls.save_config(cls.CONFIG_FILE, companies)
    
    @classmethod
    def remove_company(cls, name: str) -> bool:
        """Удаляет компанию"""
        companies = cls.load_companies()
        if name in companies:
            del companies[name]
            return cls.save_config(cls.CONFIG_FILE, companies)
        return False

class DocumentsConfig(BaseConfig):
    """Конфигурация маппинга документов"""
    
    CONFIG_FILE = 'documents.json'
    
    @classmethod
    def load_documents(cls) -> Dict[str, str]:
        """Загружает маппинг документов"""
        return cls.load_config(cls.CONFIG_FILE)
    
    @classmethod
    def add_document(cls, name: str, mapped_name: str) -> bool:
        """Добавляет маппинг документа"""
        documents = cls.load_documents()
        documents[name] = mapped_name
        return cls.save_config(cls.CONFIG_FILE, documents)
    
    @classmethod
    def remove_document(cls, name: str) -> bool:
        """Удаляет маппинг документа"""
        documents = cls.load_documents()
        if name in documents:
            del documents[name]
            return cls.save_config(cls.CONFIG_FILE, documents)
        return False

class TasksConfig(BaseConfig):
    """Конфигурация задач"""
    
    CONFIG_FILE = 'tasks.json'
    
    @classmethod
    def get_tasks(cls, include_completed: bool = False) -> List[dict]:
        """Возвращает список задач"""
        tasks = cls.load_config(cls.CONFIG_FILE)
        if not include_completed:
            return [task for task in tasks if task.get('status') != 'Завершена']
        return tasks
    
    @classmethod
    def add_task(cls, task: dict) -> bool:
        """Добавляет задачу"""
        tasks = cls.get_tasks(include_completed=True)
        tasks.append(task)
        return cls.save_config(cls.CONFIG_FILE, tasks)
    
    @classmethod
    def update_task_status(cls, thread_id: str, status: str) -> bool:
        """Обновляет статус задачи"""
        tasks = cls.get_tasks(include_completed=True)
        # Ищем все задачи с данным thread_id
        updated = False
        for task in tasks:
            if task.get('thread_id') == thread_id:
                if task['status'] != status:  # Обновляем статус только если он изменился
                    task['status'] = status
                    updated = True
                break  # Прерываем цикл после обновления первой найденной задачи
        
        # Сохраняем изменения только если статус был обновлен
        return cls.save_config(cls.CONFIG_FILE, tasks) if updated else True

class ResponsiblesConfig(BaseConfig):
    """Конфигурация маппинга ответственных"""
    
    CONFIG_FILE = 'responsibles.json'
    
    @classmethod
    def load_responsibles(cls) -> Dict[str, str]:
        """Загружает маппинг ответственных"""
        return cls.load_config(cls.CONFIG_FILE)
    
    @classmethod
    def add_responsible(cls, slack_id: str, display_name: str) -> bool:
        """Добавляет маппинг ответственного"""
        responsibles = cls.load_responsibles()
        responsibles[slack_id] = display_name
        return cls.save_config(cls.CONFIG_FILE, responsibles)
    
    @classmethod
    def remove_responsible(cls, slack_id: str) -> bool:
        """Удаляет маппинг ответственного"""
        responsibles = cls.load_responsibles()
        if slack_id in responsibles:
            del responsibles[slack_id]
            return cls.save_config(cls.CONFIG_FILE, responsibles)
        return False

class ProcessedThreadsConfig(BaseConfig):
    """Конфигурация обработанных тредов"""
    
    CONFIG_FILE = 'processed_threads.json'
    
    @classmethod
    def get_processed_threads(cls) -> List[str]:
        """Возвращает список обработанных тредов"""
        config = cls.load_config(cls.CONFIG_FILE)
        if isinstance(config, dict):
            return config.get('threads', [])
        return []
    
    @classmethod
    def add_processed_thread(cls, thread_id: str) -> bool:
        """Добавляет тред в список обработанных"""
        config = cls.load_config(cls.CONFIG_FILE)
        threads = config.get('threads', [])
        if thread_id not in threads:
            threads.append(thread_id)
            config['threads'] = threads
            return cls.save_config(cls.CONFIG_FILE, config)
        return True
    
    @classmethod
    def reset_processed_threads(cls) -> bool:
        """Сбрасывает список обработанных тредов"""
        try:
            return cls.save_config(cls.CONFIG_FILE, {'threads': []})
        except Exception as e:
            logger.error(f"Ошибка при сбросе списка тредов: {e}")
            return False
