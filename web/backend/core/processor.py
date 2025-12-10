import os
import json
import tempfile
from typing import Dict, List, Optional
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from .config import (
    CompanyConfig,
    DocumentsConfig,
    ProcessedThreadsConfig,
    TasksConfig,
    SlackConfig,
    ResponsiblesConfig,
    logger
)
from .slack_bot import SlackBot
from .mappings import parse_message, generate_filename

class DocsProcessor:
    """Обработчик документов"""
    
    def __init__(self):
        token_path = os.path.join(os.path.dirname(__file__), '..', '..', 'token.json')
        if not os.path.exists(token_path):
            raise FileNotFoundError("Отсутствует файл token.json")
        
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
        
        self.slack_bot = SlackBot()
        self.companies = CompanyConfig.load_companies()
        self.documents = DocumentsConfig.load_documents()
        self.processed_threads = ProcessedThreadsConfig.get_processed_threads()
    
    def process_threads(self) -> List[Dict]:
        processed_tasks = []
        
        try:
            threads = self.slack_bot.get_channel_threads()
            
            for thread in threads:
                thread_id = thread['thread_id']
                
                if thread_id in self.processed_threads:
                    continue
                
                first_message = thread['messages'][0]
                message_text = first_message.get('text', '')
                
                message_data = parse_message(message_text)
                if not message_data:
                    continue
                
                company = message_data['company']
                self.companies = CompanyConfig.load_companies()
                
                company_found = False
                company_key = None
                for comp in self.companies.keys():
                    if comp.lower() == company.lower():
                        company_found = True
                        company_key = comp
                        break
                
                if not company_found:
                    continue
                
                company = company_key
                message_data['company'] = company
                
                ts_for_files = first_message.get('thread_ts') or first_message.get('ts')
                files = self.slack_bot.get_thread_files(ts_for_files)
                
                existing_tasks = TasksConfig.get_tasks(include_completed=True)
                existing_task = next((t for t in existing_tasks if t['thread_id'] == thread_id), None)
                
                if existing_task:
                    task = existing_task
                else:
                    responsibles = ResponsiblesConfig.load_responsibles()
                    responsible = message_data.get('responsible')
                    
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
                    TasksConfig.add_task(task)
                
                if task['status'] == 'Завершена':
                    continue
                
                has_files = bool(files)
                has_checkmark = False
                
                config = SlackConfig.get_config()
                if config.get('check_reactions', False):
                    ts_for_reactions = first_message.get('ts')
                    has_checkmark = self.slack_bot.has_checkmark_reaction(ts_for_reactions)
                
                if has_files or has_checkmark:
                    try:
                        if has_files:
                            self._process_files(files, message_data)
                        task['status'] = 'Завершена'
                        TasksConfig.update_task_status(thread_id, 'Завершена')
                        if not existing_task or existing_task['status'] != 'Завершена':
                            processed_tasks.append(task)
                    except Exception as e:
                        TasksConfig.update_task_status(thread_id, f'Ошибка: {str(e)}')
                        continue
                
                if task['status'] == 'Завершена':
                    ProcessedThreadsConfig.add_processed_thread(thread_id)
                    self.processed_threads.append(thread_id)
            
            return processed_tasks
            
        except Exception as e:
            logger.error(f"Ошибка при обработке тредов: {e}")
            return []
    
    def _process_files(self, files: List[Dict], message_data: Dict) -> None:
        for file in files:
            temp_file = None
            temp_file_path = None
            try:
                temp_file = tempfile.NamedTemporaryFile(delete=False)
                temp_file_path = temp_file.name
                temp_file.close()
                
                file_url = file.get('url_private_download', file.get('url_private'))
                
                if not self.slack_bot.download_file(file_url, temp_file_path):
                    continue
                
                ext = os.path.splitext(file['name'])[1]
                if not ext:
                    ext = '.pdf'
                
                filename = generate_filename(message_data, ext)
                
                self._upload_to_drive(
                    temp_file_path,
                    filename,
                    self.companies[message_data['company']]
                )
            except Exception as e:
                logger.error(f"Ошибка при обработке файла: {str(e)}")
                continue
            finally:
                if temp_file_path and os.path.exists(temp_file_path):
                    try:
                        os.unlink(temp_file_path)
                    except Exception as e:
                        logger.error(f"Ошибка при удалении временного файла: {str(e)}")
    
    def _upload_to_drive(self, file_path: str, filename: str, folder_id: str) -> None:
        try:
            media = MediaFileUpload(file_path, resumable=True)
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
        try:
            if '.' in thread_id:
                thread_ts = thread_id
            else:
                if len(thread_id) > 6:
                    thread_ts = f"{thread_id[:-6]}.{thread_id[-6:]}"
                else:
                    thread_ts = thread_id
            
            return self.slack_bot.send_message(thread_ts, text)
            
        except Exception as e:
            logger.error(f"Ошибка при отправке напоминания: {e}")
            return False
    
    def reset_processed_threads(self) -> bool:
        try:
            threads_reset = ProcessedThreadsConfig.reset_processed_threads()
            tasks_reset = TasksConfig.save_json(TasksConfig.CONFIG_FILE, [])
            self.processed_threads = []
            return threads_reset and tasks_reset
        except Exception as e:
            logger.error(f"Ошибка при сбросе списка тредов: {e}")
            return False
