#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import logging
from typing import Optional
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# Настройка логирования
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class GoogleDriveClient:
    """Класс для работы с Google Drive API"""
    
    # Области доступа
    SCOPES = ['https://www.googleapis.com/auth/drive.file']
    
    def __init__(self):
        """Инициализация клиента Google Drive"""
        self.creds = None
        self.service = None
        self.initialize_credentials()
    
    def initialize_credentials(self):
        """Инициализация учетных данных"""
        creds_path = os.path.join(os.path.dirname(__file__), '..', 'credentials.json')
        token_path = os.path.join(os.path.dirname(__file__), '..', 'token.json')
        
        if os.path.exists(token_path):
            self.creds = Credentials.from_authorized_user_file(token_path, self.SCOPES)
        
        # Если нет валидных учетных данных, запрашиваем их
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists(creds_path):
                    raise FileNotFoundError(
                        "Отсутствует файл credentials.json. "
                        "Создайте проект в Google Cloud Console, "
                        "включите Google Drive API и скачайте учетные данные."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(creds_path, self.SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            # Сохраняем учетные данные
            with open(token_path, 'w') as token:
                token.write(self.creds.to_json())
        
        # Создаем сервис
        self.service = build('drive', 'v3', credentials=self.creds)
    
    def upload_file(self, file_path: str, folder_id: str, filename: Optional[str] = None) -> Optional[str]:
        """
        Загружает файл на Google Drive.
        
        Args:
            file_path: Путь к файлу
            folder_id: ID папки на Google Drive
            filename: Имя файла (если отличается от оригинального)
            
        Returns:
            ID загруженного файла или None в случае ошибки
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"Файл не найден: {file_path}")
                return None
            
            # Создаем метаданные файла
            file_metadata = {
                'name': filename or os.path.basename(file_path),
                'parents': [folder_id]
            }
            
            # Создаем медиа-файл
            media = MediaFileUpload(
                file_path,
                resumable=True
            )
            
            # Загружаем файл
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id'
            ).execute()
            
            logger.info(f"Файл загружен: {file.get('id')}")
            return file.get('id')
        except Exception as e:
            logger.error(f"Ошибка при загрузке файла: {e}")
            return None
    
    def create_folder(self, name: str, parent_id: Optional[str] = None) -> Optional[str]:
        """
        Создает папку на Google Drive.
        
        Args:
            name: Название папки
            parent_id: ID родительской папки
            
        Returns:
            ID созданной папки или None в случае ошибки
        """
        try:
            file_metadata = {
                'name': name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            if parent_id:
                file_metadata['parents'] = [parent_id]
            
            file = self.service.files().create(
                body=file_metadata,
                fields='id'
            ).execute()
            
            logger.info(f"Папка создана: {file.get('id')}")
            return file.get('id')
        except Exception as e:
            logger.error(f"Ошибка при создании папки: {e}")
            return None
    
    def get_folder_id(self, name: str, parent_id: Optional[str] = None) -> Optional[str]:
        """
        Получает ID папки по её названию.
        
        Args:
            name: Название папки
            parent_id: ID родительской папки
            
        Returns:
            ID папки или None, если папка не найдена
        """
        try:
            query = f"mimeType='application/vnd.google-apps.folder' and name='{name}'"
            if parent_id:
                query += f" and '{parent_id}' in parents"
            
            results = self.service.files().list(
                q=query,
                spaces='drive',
                fields='files(id, name)'
            ).execute()
            
            items = results.get('files', [])
            return items[0]['id'] if items else None
        except Exception as e:
            logger.error(f"Ошибка при поиске папки: {e}")
            return None
