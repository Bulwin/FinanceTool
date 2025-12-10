#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from mappings import parse_message

# Тестовое сообщение
message = "Приветствую! Пришло время подготовить отчет по доходу по Apple по компании GameGears за Декабрь @Bulwin"

# Парсим сообщение
result = parse_message(message)

# Выводим результат
print("Результат парсинга:")
if result:
    print("✓ Сообщение успешно распарсено:")
    for key, value in result.items():
        print(f"  - {key}: [{value}]")  # Добавляем скобки для визуализации границ
else:
    print("✗ Ошибка парсинга сообщения")
