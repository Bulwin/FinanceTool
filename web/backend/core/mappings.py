#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from datetime import datetime
from typing import Dict, Optional

import logging

# Создаем логгер для операций маппинга
logger = logging.getLogger('docs_packer.mappings')

# Маппинг месяцев с учетом склонений
MONTHS_MAPPING: Dict[str, str] = {
    'январь': 'JAN', 'января': 'JAN', 'январе': 'JAN', 'Январь': 'JAN',
    'февраль': 'FEB', 'февраля': 'FEB', 'феврале': 'FEB', 'Февраль': 'FEB',
    'март': 'MAR', 'марта': 'MAR', 'марте': 'MAR', 'Март': 'MAR',
    'апрель': 'APR', 'апреля': 'APR', 'апреле': 'APR', 'Апрель': 'APR',
    'май': 'MAY', 'мая': 'MAY', 'мае': 'MAY', 'Май': 'MAY',
    'июнь': 'JUN', 'июня': 'JUN', 'июне': 'JUN', 'Июнь': 'JUN',
    'июль': 'JUL', 'июля': 'JUL', 'июле': 'JUL', 'Июль': 'JUL',
    'август': 'AUG', 'августа': 'AUG', 'августе': 'AUG', 'Август': 'AUG',
    'сентябрь': 'SEP', 'сентября': 'SEP', 'сентябре': 'SEP', 'Сентябрь': 'SEP',
    'октябрь': 'OCT', 'октября': 'OCT', 'октябре': 'OCT', 'Октябрь': 'OCT',
    'ноябрь': 'NOV', 'ноября': 'NOV', 'ноябре': 'NOV', 'Ноябрь': 'NOV',
    'декабрь': 'DEC', 'декабря': 'DEC', 'декабре': 'DEC', 'Декабрь': 'DEC'
}

def normalize_month(month: str) -> Optional[str]:
    """
    Преобразует название месяца в стандартный формат (MMM)
    
    Args:
        month: Название месяца на русском языке
        
    Returns:
        Название месяца в формате MMM или None, если месяц не распознан
    """
    month = month.lower().strip()
    return MONTHS_MAPPING.get(month)

def format_period(month: str, year: Optional[str] = None) -> str:
    """
    Форматирует период в стандартный формат (MMM YY)
    
    Args:
        month: Название месяца на русском языке
        year: Год в любом формате (2024, 24 и т.д.). Если не указан, определяется автоматически
        
    Returns:
        Период в формате MMM YY (например, DEC 24)
    """
    # Нормализуем месяц
    normalized_month = normalize_month(month)
    if not normalized_month:
        logger.error(f"Неизвестный месяц: {month}")
        raise ValueError(f"Неизвестный месяц: {month}")
    
    # Если год указан явно
    if year:
        year_match = re.search(r'\d{2,4}', year)
        if not year_match:
            logger.error(f"Неверный формат года: {year}")
            raise ValueError(f"Неверный формат года: {year}")
        year_number = year_match.group()
        if len(year_number) == 4:
            year_number = year_number[-2:]
    else:
        # Определяем год автоматически
        current_date = datetime.now()
        current_year = current_date.year
        current_month = current_date.month
        
        # Получаем номер запрашиваемого месяца (1-12)
        month_numbers = {
            'JAN': 1, 'FEB': 2, 'MAR': 3, 'APR': 4, 'MAY': 5, 'JUN': 6,
            'JUL': 7, 'AUG': 8, 'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12
        }
        requested_month = month_numbers[normalized_month]
        
        # Если запрашиваемый месяц больше текущего, берем предыдущий год
        if requested_month > current_month:
            year_number = str(current_year - 1)[-2:]
        else:
            year_number = str(current_year)[-2:]
        
        logger.debug(f"Автоопределение года: текущий месяц={current_month}, "
                    f"запрошенный месяц={requested_month}, выбранный год={year_number}")
    
    return f"{normalized_month} {year_number}"

def parse_message(message: str) -> Optional[Dict[str, str]]:
    """
    Разбирает сообщение из Slack и извлекает нужные данные
    
    Формат сообщения:
    Приветствую! Пришло время подготовить [тип документа] по [контрагент] по компании [компания] за [месяц] @[ответственный]
    
    Args:
        message: Текст сообщения из Slack
        
    Returns:
        Словарь с извлеченными данными или None, если формат сообщения неверный
    """
    # Более гибкий паттерн, учитывающий возможные вариации в тексте
    # Добавляем отладочное логирование
    logger.debug(f"Начинаем парсинг сообщения: {message}")
    
    # Гибкий паттерн для сообщений
    pattern = (
        r'(?:Reminder:\s*)?'  # Опциональный префикс Reminder
        r'Приветствую!.*?'  # Приветствие с возможным текстом после
        r'подготовить\s+'  # Ключевое слово
        r'((?:отчет по доходу|отчет о расходах|выписка))'  # Тип документа
        r'(?:\s+(?:по|с)\s+)'  # Разделитель (по или с)
        r'([^по\n]+?)'  # Контрагент (все до следующего "по", исключая переносы строк)
        r'(?:\s+по\s+компании\s+)'  # Разделитель
        r'([^за\n]+?)'  # Компания (все до "за", исключая переносы строк)
        r'(?:\s+за\s+)'  # Разделитель
        r'([^@\n]+?)'  # Период (все до @ или конца строки)
        r'\s*((?:<@[^>|]+(?:\|[^>]+)?>)|(?:@\w+))'  # Ответственный (с группой захвата)
    )
    
    logger.debug(f"Используем паттерн: {pattern}")
    
    # Пробуем найти совпадение
    match = re.search(pattern, message, re.IGNORECASE | re.DOTALL)
    if not match:
        logger.warning(f"Сообщение не соответствует шаблону: {message}")
        logger.debug(f"Разбираем части сообщения:")
        parts = message.split(' ')
        logger.debug(f"Части: {parts}")
        
        # Проверяем каждую часть паттерна отдельно с выводом найденного
        if re.search(r'(?:Reminder:\s*)?Приветствую!.*?подготовить\s+', message, re.IGNORECASE):
            found = re.search(r'(?:Reminder:\s*)?Приветствую!.*?подготовить\s+', message, re.IGNORECASE).group()
            logger.debug(f"Найдено начало: {found}")
        
        if re.search(r'(?:отчет по доходу|отчет о расходах|выписка)', message, re.IGNORECASE):
            found = re.search(r'(?:отчет по доходу|отчет о расходах|выписка)', message, re.IGNORECASE).group()
            logger.debug(f"Найден тип документа: {found}")
            
        if re.search(r'(?:\s+(?:по|с)\s+)([^по\n]+?)(?:\s+по\s+компании\s+)', message, re.IGNORECASE):
            found = re.search(r'(?:\s+(?:по|с)\s+)([^по\n]+?)(?:\s+по\s+компании\s+)', message, re.IGNORECASE).group(1)
            logger.debug(f"Найден контрагент: {found}")
            
        if re.search(r'(?:\s+по\s+компании\s+)([^за\n]+?)(?:\s+за\s+)', message, re.IGNORECASE):
            found = re.search(r'(?:\s+по\s+компании\s+)([^за\n]+?)(?:\s+за\s+)', message, re.IGNORECASE).group(1)
            logger.debug(f"Найдена компания: {found}")
            
        if re.search(r'(?:\s+за\s+)([^@\n]+?)\s*(?:(?:<@[^>|]+(?:\|[^>]+)?>)|(?:@\w+))', message, re.IGNORECASE):
            found = re.search(r'(?:\s+за\s+)([^@\n]+?)\s*(?:(?:<@[^>|]+(?:\|[^>]+)?>)|(?:@\w+))', message, re.IGNORECASE).group(1)
            logger.debug(f"Найден период: {found}")
            
        if re.search(r'(?:<@[^>|]+(?:\|[^>]+)?>)|(?:@\w+)', message, re.IGNORECASE):
            found = re.search(r'(?:<@[^>|]+(?:\|[^>]+)?>)|(?:@\w+)', message, re.IGNORECASE).group()
            logger.debug(f"Найден ответственный: {found}")
        
        # Проверяем каждую часть паттерна отдельно
        if not re.match(r'^Приветствую!\s+', message, re.IGNORECASE):
            logger.debug("Не найдено 'Приветствую!' в начале")
        if not re.search(r'подготовить\s+', message, re.IGNORECASE):
            logger.debug("Не найдено 'подготовить'")
        if not re.search(r'отчет по доходу|отчет о расходах|выписка', message, re.IGNORECASE):
            logger.debug("Не найден тип документа")
        if not re.search(r'\s+по\s+', message, re.IGNORECASE):
            logger.debug("Не найдено ' по '")
        if not re.search(r'\s+по\s+компании\s+', message, re.IGNORECASE):
            logger.debug("Не найдено ' по компании '")
        if not re.search(r'\s+за\s+', message, re.IGNORECASE):
            logger.debug("Не найдено ' за '")
        if not re.search(r'(?:<@|@)\w+>?', message, re.IGNORECASE):
            logger.debug("Не найден тег пользователя")
        return None
        
    # Извлекаем данные
    doc_type, contractor, company, period, responsible = match.groups()
    
    # Логируем извлеченные данные
    logger.debug(f"Извлеченные данные:")
    logger.debug(f"- Тип документа: {doc_type}")
    logger.debug(f"- Контрагент: {contractor}")
    logger.debug(f"- Компания: {company}")
    logger.debug(f"- Период: {period}")
    logger.debug(f"- Ответственный: {responsible}")
    
    # Определяем месяц и год из периода
    current_date = datetime.now()
    
    if "предыдущий месяц" in period.lower():
        # Вычисляем предыдущий месяц
        if current_date.month == 1:
            month_num = 12
            year = str(current_date.year - 1)
        else:
            month_num = current_date.month - 1
            year = str(current_date.year)
            
        # Конвертируем номер месяца в название
        month = {
            1: 'январь', 2: 'февраль', 3: 'март', 4: 'апрель', 5: 'май', 6: 'июнь',
            7: 'июль', 8: 'август', 9: 'сентябрь', 10: 'октябрь', 11: 'ноябрь', 12: 'декабрь'
        }[month_num]
        
    elif "позапрошлый месяц" in period.lower():
        # Вычисляем позапрошлый месяц
        if current_date.month == 1:
            month_num = 11
            year = str(current_date.year - 1)
        elif current_date.month == 2:
            month_num = 12
            year = str(current_date.year - 1)
        else:
            month_num = current_date.month - 2
            year = str(current_date.year)
            
        # Конвертируем номер месяца в название
        month = {
            1: 'январь', 2: 'февраль', 3: 'март', 4: 'апрель', 5: 'май', 6: 'июнь',
            7: 'июль', 8: 'август', 9: 'сентябрь', 10: 'октябрь', 11: 'ноябрь', 12: 'декабрь'
        }[month_num]
        
    else:
        # Стандартный парсинг для конкретного месяца
        period_match = re.match(r'([а-яА-Я]+)(?:\s+(\d{2,4}))?', period)
        if not period_match:
            logger.warning(f"Не удалось распознать период: {period}")
            return None
        
        month = period_match.group(1)
        year = period_match.group(2)  # Может быть None, если год не указан
    
    try:
        formatted_period = format_period(month, year)
    except ValueError as e:
        logger.error(f"Ошибка форматирования периода: {e}")
        return None
    
    # Извлекаем ID пользователя из тега
    responsible_match = re.match(r'<@([^>|]+)(?:\|[^>]+)?>', responsible)
    if responsible_match:
        responsible = responsible_match.group(1)
    else:
        # Если это просто @username, оставляем как есть
        responsible = responsible.lstrip('@')

    return {
        'doc_type': doc_type.strip(),
        'contractor': contractor.strip(),
        'company': company.strip(),
        'period': formatted_period,
        'responsible': responsible.strip()
    }

from .config import DocumentsConfig

def generate_filename(data: Dict[str, str], extension: str) -> str:
    """
    Форматирует имя файла согласно шаблону
    
    Шаблон: [Company] [Contractor] [Document Type] [Period]
    
    Args:
        data: Словарь с данными
        extension: Расширение файла (с точкой)
        
    Returns:
        Отформатированное имя файла
    """
    # Удаляем лишние пробелы и специальные символы
    company = re.sub(r'[^\w\s]', '', data['company']).strip()
    contractor = re.sub(r'[^\w\s]', '', data['contractor']).strip()
    
    # Получаем маппинг документов
    doc_mappings = DocumentsConfig.load_documents()
    doc_type_lower = data['doc_type'].lower().strip()
    
    # Логируем для отладки
    logger.debug(f"Тип документа из сообщения: {data['doc_type']}")
    logger.debug(f"Доступные маппинги: {doc_mappings}")
    logger.debug(f"Ищем маппинг для: {doc_type_lower}")
    
    # Используем маппинг или оригинальное значение, если маппинг не найден
    if doc_type_lower in doc_mappings:
        doc_type = doc_mappings[doc_type_lower]
        logger.debug(f"Найден маппинг: {doc_type}")
    else:
        doc_type = data['doc_type']
        logger.debug(f"Маппинг не найден, используем оригинальное значение: {doc_type}")
    
    doc_type = re.sub(r'[^\w\s]', '', doc_type).strip()
    
    period = data['period'].strip()
    
    # Собираем имя файла
    return f"{company} {contractor} {doc_type} {period}{extension}"
