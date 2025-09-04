import os
from datetime import datetime

class Settings:
    """Настройки приложения для локальной версии"""
    
    # Настройки окна
    WINDOW_TITLE = "Голосовой блокнот Pro (Локальная версия)"
    GEOMETRY = "800x600"
    FONT_SETTINGS = ("Roboto", 14)
    
    # Настройки аудио
    SAMPLE_RATE = 16000
    BLOCK_SIZE = 8000
    CHANNELS = 1
    
    # Настройки формата даты/времени
    DATE_FORMAT = "%d.%m.%Y"
    TIME_FORMAT = "%H:%M:%S"
    DATETIME_FORMAT = f"[{DATE_FORMAT} {TIME_FORMAT}]"
    
    # Настройки экспорта
    EXPORT_FOLDER = "voice_data"
    EXCEL_FILENAME_PREFIX = "voice_messages"
    
    # Настройки сессии
    SESSION_TIMEOUT = 3600  # 1 час в секундах
    
    @classmethod
    def get_current_datetime(cls):
        """Возвращает текущую дату и время в заданном формате"""
        now = datetime.now()
        return now.strftime(cls.DATETIME_FORMAT)
    
    @classmethod
    def get_current_date(cls):
        """Возвращает текущую дату"""
        return datetime.now().strftime(cls.DATE_FORMAT)
    
    @classmethod
    def get_current_time(cls):
        """Возвращает текущее время"""
        return datetime.now().strftime(cls.TIME_FORMAT)
    
    @classmethod
    def ensure_export_folder(cls):
        """Создает папку для экспорта, если она не существует"""
        if not os.path.exists(cls.EXPORT_FOLDER):
            os.makedirs(cls.EXPORT_FOLDER)
        return cls.EXPORT_FOLDER
