#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import json
import tempfile
import requests
from typing import Dict, List, Optional, Tuple
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from .config import SlackConfig, logger
from .mappings import parse_message, generate_filename

class SlackBot:
    """Бот для работы со Slack"""
    
    def __init__(self):
        """Инициализация бота"""
        config = SlackConfig.get_config()
        self.client = WebClient(token=config.get('bot_token'))
        self.channel = config.get('channel')
        
        if not self.channel:
            raise ValueError("Не указан ID канала в конфигурации")
    
    def get_channel_threads(self) -> List[Dict]:
        """
        Получает список тредов из канала
        
        Returns:
            Список тредов с их сообщениями
        """
        try:
            logger.info(f"Начинаем получение истории канала {self.channel}")
            threads = []
            cursor = None
            page = 1
            
            while True:
                logger.info(f"Загружаем страницу {page} истории канала")
                # Получаем историю канала с пагинацией
                result = self.client.conversations_history(
                    channel=self.channel,
                    limit=100,  # Максимальное количество сообщений за запрос
                    cursor=cursor
                )
                
                messages = result['messages']
                logger.info(f"Получено {len(messages)} сообщений на странице {page}")
                
                # Создаем множество для отслеживания обработанных thread_ts
                processed_ts = set()
                
                for message in messages:
                    # Логируем каждое сообщение для отладки
                    message_text = message.get('text', '')
                    logger.info(f"Проверяем сообщение: {message_text}")
                    logger.info(f"Метаданные сообщения: ts={message.get('ts')}, thread_ts={message.get('thread_ts')}")
                    
                    # Используем ts как thread_ts если это первое сообщение треда
                    thread_ts = message.get('thread_ts') or message.get('ts')
                    if not thread_ts:
                        logger.info("Сообщение без timestamp, пропускаем")
                        continue
                        
                    # Пропускаем, если этот thread_ts уже обработан
                    if thread_ts in processed_ts:
                        logger.info(f"Тред {thread_ts} уже обработан в этой сессии")
                        continue
                        
                    logger.info(f"Обрабатываем тред {thread_ts}")
                    
                    # Пропускаем системные сообщения
                    if "has joined the channel" in message.get('text', ''):
                        logger.info("Пропускаем системное сообщение о присоединении к каналу")
                        continue
                        
                    try:
                        # Получаем сообщения треда
                        thread = self.client.conversations_replies(
                            channel=self.channel,
                            ts=thread_ts
                        )
                        logger.info(f"Получены ответы для треда {thread_ts}")
                        
                        if thread['messages']:
                            first_message = thread['messages'][0].get('text', '')
                            logger.info(f"В треде {len(thread['messages'])} сообщений")
                            logger.info(f"Первое сообщение: {first_message}")
                            
                            thread_id = thread_ts.replace('.', '')
                            thread_data = {
                                'thread_id': thread_id,
                                'messages': thread['messages']
                            }
                            threads.append(thread_data)
                            processed_ts.add(thread_ts)
                            logger.info(f"Тред {thread_ts} добавлен в список")
                                
                    except Exception as e:
                        logger.info(f"Сообщение {thread_ts} не является тредом: {e}")
                
                # Проверяем, есть ли еще сообщения
                has_more = result.get('has_more', False)
                cursor = result.get('response_metadata', {}).get('next_cursor')
                
                logger.info(f"Проверка следующей страницы: has_more={has_more}, cursor={cursor}")
                
                if not has_more:
                    logger.info("Достигнут конец истории канала")
                    break
                
                if not cursor:
                    logger.info("Нет курсора для следующей страницы")
                    break
                
                logger.info(f"Переходим к следующей странице с курсором: {cursor}")
                
                page += 1
            
            logger.info(f"Завершено получение истории канала. Всего найдено {len(threads)} тредов")
            return threads
            
        except SlackApiError as e:
            logger.error(f"Ошибка при получении тредов: {e}")
            return []
    
    def get_message_reactions(self, message_ts: str) -> List[str]:
        """
        Получает список реакций на сообщение
        
        Args:
            message_ts: ID сообщения
            
        Returns:
            Список имен реакций
        """
        try:
            result = self.client.reactions_get(
                channel=self.channel,
                timestamp=message_ts
            )
            if result.get('message', {}).get('reactions'):
                return [reaction['name'] for reaction in result['message']['reactions']]
            return []
        except SlackApiError as e:
            logger.error(f"Ошибка при получении реакций: {e}")
            return []

    def get_thread_files(self, thread_ts: str) -> List[Dict]:
        """
        Получает список файлов из треда или сообщения
        
        Args:
            thread_ts: ID треда или сообщения
            
        Returns:
            Список файлов
        """
        try:
            logger.info(f"Получаем файлы из {thread_ts}")
            
            try:
                # Пробуем получить сообщения треда
                result = self.client.conversations_replies(
                    channel=self.channel,
                    ts=thread_ts
                )
                logger.info(f"Получено {len(result['messages'])} сообщений в треде")
            except Exception as e:
                # Если это не тред, получаем одно сообщение
                logger.info(f"Получаем одиночное сообщение: {e}")
                result = self.client.conversations_history(
                    channel=self.channel,
                    latest=thread_ts,
                    limit=1,
                    inclusive=True
                )
                logger.info("Получено одиночное сообщение")
            
            files = []
            for message in result['messages']:
                if message.get('files'):
                    logger.info(f"В сообщении найдено {len(message['files'])} файлов")
                    for file in message['files']:
                        logger.info(f"Файл: {file.get('name')} ({file.get('mimetype')})")
                    files.extend(message['files'])
            
            logger.info(f"Всего найдено {len(files)} файлов в треде")
            return files
            
        except SlackApiError as e:
            logger.error(f"Ошибка при получении файлов: {e}")
            return []
    
    def download_file(self, file_url: str, temp_file_path: str) -> bool:
        """
        Скачивает файл во временный файл
        
        Args:
            file_url: URL файла
            temp_file_path: Путь к временному файлу
            
        Returns:
            True если файл успешно скачан, иначе False
        """
        try:
            logger.info(f"Скачиваем файл: {file_url}")
            headers = {'Authorization': f"Bearer {self.client.token}"}
            response = requests.get(file_url, headers=headers, stream=True)
            response.raise_for_status()
            
            with open(temp_file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при скачивании файла: {e}")
            return None
    
    def has_checkmark_reaction(self, message_ts: str) -> bool:
        """
        Проверяет наличие реакции с галочкой на сообщении
        
        Args:
            message_ts: ID сообщения
            
        Returns:
            True если есть реакция с галочкой, иначе False
        """
        try:
            result = self.client.reactions_get(
                channel=self.channel,
                timestamp=message_ts
            )
            if result.get('message', {}).get('reactions'):
                for reaction in result['message']['reactions']:
                    if 'check_mark' in reaction['name'].lower():
                        return True
            return False
        except SlackApiError as e:
            logger.error(f"Ошибка при получении реакций: {e}")
            return False

    def send_message(self, thread_ts: str, text: str) -> bool:
        """
        Отправляет сообщение в тред
        
        Args:
            thread_ts: ID треда
            text: Текст сообщения
            
        Returns:
            True если сообщение отправлено, иначе False
        """
        try:
            self.client.chat_postMessage(
                channel=self.channel,
                thread_ts=thread_ts,
                text=text
            )
            return True
            
        except SlackApiError as e:
            logger.error(f"Ошибка при отправке сообщения: {e}")
            return False
