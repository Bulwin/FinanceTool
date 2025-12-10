#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

def get_token():
    """Получает токен для доступа к Google Drive"""
    creds = None
    token_path = os.path.join(os.path.dirname(__file__), '..', 'token.json')
    credentials_path = os.path.join(os.path.dirname(__file__), '..', 'credentials.json')
    
    # Проверяем наличие credentials.json
    if not os.path.exists(credentials_path):
        print("Отсутствует файл credentials.json!")
        print("1. Перейдите в Google Cloud Console")
        print("2. Создайте проект или выберите существующий")
        print("3. Включите Google Drive API")
        print("4. Создайте учетные данные OAuth 2.0")
        print("5. Скачайте файл JSON и сохраните как credentials.json")
        return
    
    # Проверяем наличие существующего токена
    if os.path.exists(token_path):
        try:
            creds = Credentials.from_authorized_user_file(
                token_path,
                ['https://www.googleapis.com/auth/drive.file']
            )
        except Exception as e:
            print(f"Ошибка при загрузке токена: {e}")
            creds = None
    
    # Если нет валидного токена, получаем новый
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Ошибка при обновлении токена: {e}")
                creds = None
        
        if not creds:
            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    credentials_path,
                    ['https://www.googleapis.com/auth/drive.file']
                )
                creds = flow.run_local_server(port=0)
            except Exception as e:
                print(f"Ошибка при получении токена: {e}")
                return
        
        # Сохраняем токен
        try:
            with open(token_path, 'w') as f:
                token_data = {
                    'token': creds.token,
                    'refresh_token': creds.refresh_token,
                    'token_uri': creds.token_uri,
                    'client_id': creds.client_id,
                    'client_secret': creds.client_secret,
                    'scopes': creds.scopes,
                }
                if hasattr(creds, 'expiry'):
                    token_data['expiry'] = creds.expiry.isoformat()
                json.dump(token_data, f)
            print("Токен успешно получен и сохранен")
        except Exception as e:
            print(f"Ошибка при сохранении токена: {e}")
            return

if __name__ == '__main__':
    get_token()
