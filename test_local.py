#!/usr/bin/env python3
"""
Тестовый скрипт для проверки локальной версии голосового блокнота
"""

import sys
import os
import logging
from datetime import datetime

# Добавляем корневую папку проекта в путь
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.local_storage import LocalStorage
from config.settings import Settings

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_local_storage():
    """Тестирование локального хранилища"""
    print("🔍 Тестирование локального хранилища...")
    print(f"Папка для данных: {Settings.EXPORT_FOLDER}")
    print("-" * 50)
    
    try:
        storage = LocalStorage()
        
        # Тестирование создания сессии
        session_file = storage.create_session_file()
        if session_file and os.path.exists(session_file):
            print(f"✅ Файл сессии создан: {os.path.basename(session_file)}")
        else:
            print("❌ Ошибка создания файла сессии")
            return False
        
        # Тестирование добавления сообщений
        test_messages = [
            "Первое тестовое сообщение",
            "Второе тестовое сообщение",
            "Третье тестовое сообщение с датой и временем"
        ]
        
        for i, message in enumerate(test_messages, 1):
            if storage.add_message(message):
                print(f"✅ Сообщение {i} добавлено: {message[:30]}...")
            else:
                print(f"❌ Ошибка добавления сообщения {i}")
                return False
        
        # Тестирование получения сообщений
        messages = storage.get_all_messages()
        if messages:
            print(f"✅ Получено {len(messages)} сообщений")
            for msg in messages:
                print(f"   - [{msg['Дата и время']}] {msg['Текст сообщения'][:30]}...")
        else:
            print("❌ Ошибка получения сообщений")
            return False
        
        # Тестирование статистики
        stats = storage.get_session_statistics()
        if stats:
            print("✅ Статистика получена:")
            print(f"   - Всего сообщений: {stats.get('total_messages', 0)}")
            print(f"   - ID сессии: {stats.get('session_id', 'N/A')}")
            print(f"   - Первое сообщение: {stats.get('first_message', 'N/A')}")
            print(f"   - Последнее сообщение: {stats.get('last_message', 'N/A')}")
        else:
            print("❌ Ошибка получения статистики")
            return False
        
        # Тестирование экспорта
        export_file = storage.export_session_to_excel()
        if export_file and os.path.exists(export_file):
            print(f"✅ Экспорт выполнен: {os.path.basename(export_file)}")
        else:
            print("❌ Ошибка экспорта")
            return False
        
        # Тестирование списка сессий
        sessions = storage.list_all_sessions()
        if sessions:
            print(f"✅ Найдено {len(sessions)} сессий:")
            for session in sessions[:3]:  # Показываем первые 3
                print(f"   - {session['name']} ({session['message_count']} сообщений)")
        else:
            print("❌ Ошибка получения списка сессий")
            return False
        
        print("\n🎉 Все тесты локального хранилища пройдены успешно!")
        return True
        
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
    print(f"Папка для данных: {Settings.EXPORT_FOLDER}")
    print("-" * 50)

def test_file_structure():
    """Проверка структуры файлов проекта"""
    print("🔍 Проверка структуры файлов...")
    
    required_files = [
        'app.py',
        'config/settings.py',
        'utils/text_editor.py',
        'utils/datetime_utils.py',
        'utils/local_storage.py'
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - не найден")
    
    print("-" * 50)

def main():
    """Основная функция тестирования"""
    print("🚀 Запуск тестов голосового блокнота Pro (Локальная версия)")
    print("=" * 70)
    
    # Проверка структуры файлов
    test_file_structure()
    
    # Проверка настроек
    test_settings()
    
    # Тестирование локального хранилища
    success = test_local_storage()
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 Все тесты пройдены! Приложение готово к работе.")
        print("\nСледующие шаги:")
        print("1. Убедитесь, что модель Vosk находится в папке 'model/'")
        print("2. Запустите приложение: python app.py")
        print("3. Начните запись голоса и тестируйте функции")
        print("\n📁 Все данные будут сохраняться в папке 'voice_data/'")
        print("📊 Каждая сессия создает отдельный Excel файл")
    else:
        print("❌ Тесты не пройдены. Проверьте настройки и повторите попытку.")
        print("\nВозможные проблемы:")
        print("1. Отсутствуют необходимые файлы")
        print("2. Проблемы с правами доступа к папкам")
        print("3. Ошибки в коде")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())


