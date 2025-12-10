#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import tempfile
from typing import Dict, List, Optional
from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

from config import (
    CompanyConfig,
    DocumentsConfig,
    ProcessedThreadsConfig,
    TasksConfig,
    SlackConfig,
    ResponsiblesConfig,
    logger
)
from slack_bot import SlackBot
from mappings import parse_message, generate_filename

class DocsProcessor:
    """Обработчик документов"""
    
    def __init__(self):
        """Инициализация обработчика"""
        # Инициализируем Google Drive API
        token_path = os.path.join(os.path.dirname(__file__), '..', 'token.json')
        if not os.path.exists(token_path):
            raise FileNotFoundError(
                "Отсутствует файл token.json. Запустите get_token.bat для получения токена."
            )
        
        try:
            with open(token_path, 'r') as f:
                token_data = json.load(f)
            
            creds = Credentials.from_authorized_user_info(
                token_data,
                ['https://www.googleapis.com/auth/drive.file']
            )
            
            self.drive_service = build('drive', 'v3', credentials=creds)
            
        except Exception as e:
            logger.error(f"Ошибка при инициализации Google Drive API: {e}")
            raise
        
        # Инициализируем Slack бота
        self.slack_bot = SlackBot()
        
        # Загружаем конфигурацию
        self.companies = CompanyConfig.load_companies()
        self.documents = DocumentsConfig.load_documents()
        self.processed_threads = ProcessedThreadsConfig.get_processed_threads()
    
    def process_threads(self) -> List[Dict]:
        """
        Обрабатывает новые треды
        
        Returns:
            Список обработанных задач
        """
        processed_tasks = []
        
        try:
            # Получаем треды из канала
            threads = self.slack_bot.get_channel_threads()
            
            for thread in threads:
                thread_id = thread['thread_id']
                
                # Проверяем, обработан ли тред
                if thread_id in self.processed_threads:
                    logger.info(f"Тред {thread_id} уже обработан, пропускаем")
                    continue
                
                logger.info(f"Найден необработанный тред {thread_id}")
                
                # Получаем первое сообщение треда
                first_message = thread['messages'][0]
                message_text = first_message.get('text', '')
                ts = first_message.get('ts', '')
                logger.info(f"Обрабатываем сообщение [{ts}]: {message_text}")
                
                # Проверяем наличие thread_ts
                logger.info(f"thread_ts: {first_message.get('thread_ts')}")
                logger.info(f"ts: {first_message.get('ts')}")
                
                from mappings import parse_message
                message_data = parse_message(message_text)
                if not message_data:
                    logger.warning(f"Не удалось распарсить сообщение: {message_text}")
                    logger.warning("Пропускаем сообщение и продолжаем обработку")
                    continue
                
                logger.info(f"Распарсенные данные: {message_data}")
                
                # Проверяем наличие компании
                company = message_data['company']
                # Перезагружаем список компаний перед проверкой
                self.companies = CompanyConfig.load_companies()
                logger.info(f"Загруженные компании: {self.companies}")
                logger.info(f"Проверяем компанию: {company}")
                
                # Проверяем с учетом регистра
                company_found = False
                company_key = None
                for comp in self.companies.keys():
                    if comp.lower() == company.lower():
                        company_found = True
                        company_key = comp
                        break
                
                if not company_found:
                    logger.warning(f"Компания не найдена: {company}")
                    logger.warning(f"Доступные компании: {list(self.companies.keys())}")
                    continue
                
                # Используем правильный ключ из конфигурации
                company = company_key
                # Обновляем имя компании в данных сообщения
                message_data['company'] = company
                
                # Получаем файлы из треда или сообщения
                ts_for_files = first_message.get('thread_ts') or first_message.get('ts')
                logger.info(f"Получаем файлы для ts={ts_for_files}")
                files = self.slack_bot.get_thread_files(ts_for_files)
                
                # Проверяем существующие задачи
                existing_tasks = TasksConfig.get_tasks(include_completed=True)
                existing_task = next((t for t in existing_tasks if t['thread_id'] == thread_id), None)
                
                if existing_task:
                    logger.info(f"Задача с thread_id {thread_id} уже существует")
                    task = existing_task
                else:
                    # Создаем новую задачу
                    # Получаем маппинг ответственных
                    responsibles = ResponsiblesConfig.load_responsibles()
                    responsible = message_data.get('responsible')
                    
                    # Если есть маппинг для ответственного, используем его
                    if responsible and responsible in responsibles:
                        responsible = responsibles[responsible]
                    
                    task = {
                        'thread_id': thread_id,
                        'company': company,
                        'contractor': message_data['contractor'],
                        'doc_type': message_data['doc_type'],
                        'period': message_data['period'],
                        'responsible': responsible,
                        'status': 'В работе'
                    }
                    # Создаем и сохраняем задачу
                    TasksConfig.add_task(task)
                
                # Пропускаем уже завершенные задачи
                if task['status'] == 'Завершена':
                    logger.info(f"Задача {thread_id} уже завершена, пропускаем")
                    continue
                
                # Проверяем файлы и реакции
                has_files = bool(files)
                has_checkmark = False
                
                # Проверяем реакции если включена соответствующая настройка
                config = SlackConfig.get_config()
                if config.get('check_reactions', False):
                    ts_for_reactions = first_message.get('ts')
                    has_checkmark = self.slack_bot.has_checkmark_reaction(ts_for_reactions)
                    logger.info(f"Проверка реакций для {ts_for_reactions}: {'есть галочка' if has_checkmark else 'нет галочки'}")
                
                # Если есть файлы или стоит галочка, обрабатываем
                if has_files or has_checkmark:
                    try:
                        if has_files:
                            logger.info(f"Начинаем обработку файлов для треда {thread_id}")
                            self._process_files(files, message_data)
                            logger.info(f"Обработка файлов для треда {thread_id} завершена")
                        task['status'] = 'Завершена'
                        # Обновляем статус задачи
                        TasksConfig.update_task_status(thread_id, 'Завершена')
                        # Добавляем в список обработанных только если задача не была завершена ранее
                        if not existing_task or existing_task['status'] != 'Завершена':
                            processed_tasks.append(task)
                    except Exception as e:
                        error_msg = str(e)
                        logger.error(f"Ошибка при обработке файлов: {error_msg}")
                        # Обновляем статус задачи при ошибке
                        TasksConfig.update_task_status(thread_id, f'Ошибка: {error_msg}')
                        continue
                
                # Отмечаем тред как обработанный только если нет ошибок
                if task['status'] == 'Завершена':
                    ProcessedThreadsConfig.add_processed_thread(thread_id)
                    self.processed_threads.append(thread_id)
                    logger.info(f"Тред {thread_id} отмечен как обработанный")
            
            return processed_tasks
            
        except Exception as e:
            logger.error(f"Ошибка при обработке тредов: {e}")
            return []
    
    def _process_files(self, files: List[Dict], message_data: Dict) -> None:
        """
        Обрабатывает файлы из треда
        
        Args:
            files: Список файлов
            message_data: Данные из сообщения
        """
        for file in files:
            temp_file = None
            temp_file_path = None
            try:
                # Создаем временный файл
                temp_file = tempfile.NamedTemporaryFile(delete=False)
                temp_file_path = temp_file.name
                temp_file.close()
                
                # Получаем URL файла
                file_url = file.get('url_private_download', file.get('url_private'))
                
                # Скачиваем файл
                if not self.slack_bot.download_file(file_url, temp_file_path):
                    continue
                
                # Добавляем расширение файла
                ext = os.path.splitext(file['name'])[1]
                if not ext:
                    ext = '.pdf'  # По умолчанию PDF
                
                # Генерируем имя файла
                from mappings import generate_filename
                filename = generate_filename(message_data, ext)
                
                # Загружаем файл на Google Drive
                self._upload_to_drive(
                    temp_file_path,
                    filename,
                    self.companies[message_data['company']]
                )
            except Exception as e:
                logger.error(f"Ошибка при обработке файла: {str(e)}")
                continue
            finally:
                # Удаляем временный файл
                if temp_file_path and os.path.exists(temp_file_path):
                    try:
                        os.unlink(temp_file_path)
                    except Exception as e:
                        logger.error(f"Ошибка при удалении временного файла: {str(e)}")
    
    def _upload_to_drive(self, file_path: str, filename: str, folder_id: str) -> None:
        """
        Загружает файл на Google Drive
        
        Args:
            file_path: Путь к файлу
            filename: Имя файла
            folder_id: ID папки на Google Drive
        """
        try:
            # Создаем медиа-файл
            media = MediaFileUpload(
                file_path,
                resumable=True
            )
            
            # Загружаем файл
            file_metadata = {
                'name': filename,
                'parents': [folder_id]
            }
            
            self.drive_service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id'
            ).execute()
            
        except Exception as e:
            logger.error(f"Ошибка при загрузке файла на Google Drive: {e}")
            raise
    
    def send_reminder(self, thread_id: str, responsible: str, text: str) -> bool:
        """
        Отправляет напоминание в тред
        
        Args:
            thread_id: ID треда
            responsible: Ответственный
            text: Текст напоминания
            
        Returns:
            True если напоминание отправлено, иначе False
        """
        try:
            # Проверяем формат thread_id
            logger.info(f"Отправка напоминания в тред {thread_id}")
            
            # Если thread_id уже содержит точку, используем его как есть
            if '.' in thread_id:
                thread_ts = thread_id
            else:
                # Иначе добавляем точку в правильной позиции
                # Slack timestamp имеет формат XXXXXXXXXX.YYYYYY
                # где X - секунды, Y - микросекунды
                if len(thread_id) > 6:
                    thread_ts = f"{thread_id[:-6]}.{thread_id[-6:]}"
                else:
                    thread_ts = thread_id
            
            logger.info(f"Используем thread_ts: {thread_ts}")
            return self.slack_bot.send_message(thread_ts, text)
            
        except Exception as e:
            logger.error(f"Ошибка при отправке напоминания: {e}")
            logger.error(f"thread_id: {thread_id}, тип: {type(thread_id)}")
            return False
    
    def reset_processed_threads(self) -> bool:
        """
        Сбрасывает список обработанных тредов и очищает задачи
        
        Returns:
            True если список сброшен, иначе False
        """
        try:
            # Сбрасываем список обработанных тредов
            threads_reset = ProcessedThreadsConfig.reset_processed_threads()
            # Очищаем список задач
            tasks_reset = TasksConfig.save_json(TasksConfig.CONFIG_FILE, [])
            # Очищаем локальный список обработанных тредов
            self.processed_threads = []
            return threads_reset and tasks_reset
        except Exception as e:
            logger.error(f"Ошибка при сбросе списка тредов: {e}")
            return False
