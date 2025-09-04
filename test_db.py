#!/usr/bin/env python3
"""
Тестовый скрипт для проверки подключения к базе данных
"""

import sys
import os
import logging
from datetime import datetime

# Добавляем корневую папку проекта в путь
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.connection import DatabaseConnection
from config.settings import Settings

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Тестирование подключения к базе данных"""
    print("🔍 Тестирование подключения к базе данных...")
    print(f"Хост: {Settings.DB_HOST}")
    print(f"Порт: {Settings.DB_PORT}")
    print(f"База данных: {Settings.DB_NAME}")
    print(f"Пользователь: {Settings.DB_USER}")
    print("-" * 50)
    
    try:
        with DatabaseConnection() as db:
            if db.connect():
                print("✅ Подключение к базе данных успешно!")
                
                # Тестирование создания таблиц
                if db.create_tables():
                    print("✅ Таблицы успешно созданы/проверены")
                else:
                    print("❌ Ошибка создания таблиц")
                    return False
                
                # Тестирование вставки данных
                test_message = f"Тестовое сообщение от {datetime.now()}"
                message_id = db.insert_message(test_message, "test_session")
                
                if message_id:
                    print(f"✅ Тестовое сообщение добавлено с ID: {message_id}")
                else:
                    print("❌ Ошибка добавления тестового сообщения")
                    return False
                
                # Тестирование получения данных
                messages = db.get_all_messages("test_session")
                if messages:
                    print(f"✅ Получено {len(messages)} сообщений")
                    for msg in messages[:3]:  # Показываем первые 3
                        print(f"   - [{msg['timestamp']}] {msg['message_text'][:50]}...")
                else:
                    print("❌ Ошибка получения сообщений")
                    return False
                
                # Тестирование статистики
                stats = db.get_statistics()
                if stats:
                    print("✅ Статистика получена:")
                    print(f"   - Всего сообщений: {stats.get('total_messages', 0)}")
                    print(f"   - Сессий: {stats.get('total_sessions', 0)}")
                    print(f"   - Первое сообщение: {stats.get('first_message', 'N/A')}")
                    print(f"   - Последнее сообщение: {stats.get('last_message', 'N/A')}")
                else:
                    print("❌ Ошибка получения статистики")
                    return False
                
                print("\n🎉 Все тесты пройдены успешно!")
                return True
                
            else:
                print("❌ Ошибка подключения к базе данных")
                return False
                
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        logger.error(f"Ошибка тестирования: {e}")
        return False

def test_settings():
    """Тестирование настроек приложения"""
    print("🔍 Проверка настроек приложения...")
    print(f"Название окна: {Settings.WINDOW_TITLE}")
    print(f"Размер окна: {Settings.GEOMETRY}")
    print(f"Частота дискретизации: {Settings.SAMPLE_RATE}")
    print(f"Формат даты: {Settings.DATE_FORMAT}")
    print(f"Формат времени: {Settings.TIME_FORMAT}")
    print(f"Текущая дата/время: {Settings.get_current_datetime()}")
    print("-" * 50)

def test_environment():
    """Проверка переменных окружения"""
    print("🔍 Проверка переменных окружения...")
    
    required_vars = ['DB_HOST', 'DB_PORT', 'DB_NAME', 'DB_USER', 'DB_PASSWORD']
    
    for var in required_vars:
        value = getattr(Settings, var, None)
        if value:
            # Скрываем пароль
            if var == 'DB_PASSWORD':
                print(f"✅ {var}: {'*' * len(value)}")
            else:
                print(f"✅ {var}: {value}")
        else:
            print(f"❌ {var}: не установлена")
    
    print("-" * 50)

def main():
    """Основная функция тестирования"""
    print("🚀 Запуск тестов голосового блокнота Pro")
    print("=" * 60)
    
    # Проверка настроек
    test_settings()
    
    # Проверка переменных окружения
    test_environment()
    
    # Тестирование базы данных
    success = test_database_connection()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 Все тесты пройдены! Приложение готово к работе.")
        print("\nСледующие шаги:")
        print("1. Убедитесь, что модель Vosk находится в папке 'model/'")
        print("2. Запустите приложение: python app.py")
        print("3. Начните запись голоса и тестируйте функции")
    else:
        print("❌ Тесты не пройдены. Проверьте настройки и повторите попытку.")
        print("\nВозможные проблемы:")
        print("1. Неправильные параметры подключения к БД")
        print("2. База данных недоступна")
        print("3. Неверные права доступа")
        print("4. Проблемы с сетью")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())


