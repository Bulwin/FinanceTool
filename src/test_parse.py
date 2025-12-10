#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from mappings import parse_message
import logging

# Настраиваем логирование
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('test_parse')

def test_message(message: str) -> None:
    """Тестирует парсинг одного сообщения"""
    print(f"\nСообщение: {message}")
    print("-" * 50)
    
    try:
        result = parse_message(message)
        if result:
            print("✓ Успешно распарсено:")
            for key, value in result.items():
                print(f"  - {key}: {value}")
        else:
            print("✗ Ошибка парсинга")
            print("Результат: None")
    except Exception as e:
        print(f"✗ Исключение при парсинге: {str(e)}")

# Тестовые сообщения
messages = [
    "Приветствую! Пришло время подготовить отчет по доходу по Google по компании Winchange за Декабрь <@U014A3G6LDB>",
    "Приветствую! Пришло время подготовить отчет по доходу по Apple по компании GameGears за Декабрь @Bulwin"
]

print("=== Тестирование парсинга сообщений ===")
for i, message in enumerate(messages, 1):
    print(f"\nТест #{i}")
    test_message(message)
