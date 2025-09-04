from datetime import datetime, timedelta
import logging
from config.settings import Settings

logger = logging.getLogger(__name__)

class DateTimeUtils:
    """Утилиты для работы с датой и временем"""
    
    @staticmethod
    def get_formatted_datetime():
        """Возвращает текущую дату и время в заданном формате"""
        return Settings.get_current_datetime()
    
    @staticmethod
    def get_formatted_date():
        """Возвращает текущую дату в заданном формате"""
        return Settings.get_current_date()
    
    @staticmethod
    def get_formatted_time():
        """Возвращает текущее время в заданном формате"""
        return Settings.get_current_time()
    
    @staticmethod
    def format_datetime_with_text(text):
        """Форматирует текст с добавлением даты и времени"""
        datetime_prefix = DateTimeUtils.get_formatted_datetime()
        return f"{datetime_prefix} {text}"
    
    @staticmethod
    def parse_datetime_string(datetime_str):
        """Парсит строку даты и времени в объект datetime"""
        try:
            # Убираем квадратные скобки если есть
            datetime_str = datetime_str.strip('[]')
            return datetime.strptime(datetime_str, f"{Settings.DATE_FORMAT} {Settings.TIME_FORMAT}")
        except ValueError as e:
            logger.error(f"Ошибка парсинга даты: {e}")
            return None
    
    @staticmethod
    def is_same_day(datetime1, datetime2):
        """Проверяет, являются ли две даты одним днем"""
        if isinstance(datetime1, str):
            datetime1 = DateTimeUtils.parse_datetime_string(datetime1)
        if isinstance(datetime2, str):
            datetime2 = DateTimeUtils.parse_datetime_string(datetime2)
        
        if datetime1 and datetime2:
            return datetime1.date() == datetime2.date()
        return False
    
    @staticmethod
    def get_date_range(days_back=7):
        """Возвращает диапазон дат для последних N дней"""
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days_back)
        return start_date, end_date
    
    @staticmethod
    def get_week_range():
        """Возвращает диапазон дат для текущей недели"""
        today = datetime.now().date()
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        return start_of_week, end_of_week
    
    @staticmethod
    def get_month_range():
        """Возвращает диапазон дат для текущего месяца"""
        today = datetime.now().date()
        start_of_month = today.replace(day=1)
        if today.month == 12:
            end_of_month = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end_of_month = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
        return start_of_month, end_of_month
    
    @staticmethod
    def format_duration(seconds):
        """Форматирует продолжительность в секундах в читаемый вид"""
        if seconds < 60:
            return f"{seconds} сек"
        elif seconds < 3600:
            minutes = seconds // 60
            return f"{minutes} мин {seconds % 60} сек"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours} ч {minutes} мин"
    
    @staticmethod
    def get_time_difference(datetime1, datetime2):
        """Возвращает разность между двумя датами в секундах"""
        if isinstance(datetime1, str):
            datetime1 = DateTimeUtils.parse_datetime_string(datetime1)
        if isinstance(datetime2, str):
            datetime2 = DateTimeUtils.parse_datetime_string(datetime2)
        
        if datetime1 and datetime2:
            return abs((datetime2 - datetime1).total_seconds())
        return 0
    
    @staticmethod
    def is_recent_message(datetime_str, minutes=5):
        """Проверяет, является ли сообщение недавним (последние N минут)"""
        message_time = DateTimeUtils.parse_datetime_string(datetime_str)
        if message_time:
            time_diff = DateTimeUtils.get_time_difference(message_time, datetime.now())
            return time_diff <= minutes * 60
        return False
    
    @staticmethod
    def get_session_id():
        """Генерирует уникальный ID сессии на основе текущего времени"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    @staticmethod
    def validate_datetime_format(datetime_str):
        """Проверяет корректность формата даты и времени"""
        try:
            DateTimeUtils.parse_datetime_string(datetime_str)
            return True
        except:
            return False
    
    @staticmethod
    def get_readable_datetime(datetime_obj):
        """Возвращает читаемое представление даты и времени"""
        if isinstance(datetime_obj, str):
            datetime_obj = DateTimeUtils.parse_datetime_string(datetime_obj)
        
        if datetime_obj:
            now = datetime.now()
            diff = now - datetime_obj
            
            if diff.days == 0:
                if diff.seconds < 60:
                    return "только что"
                elif diff.seconds < 3600:
                    minutes = diff.seconds // 60
                    return f"{minutes} мин назад"
                else:
                    hours = diff.seconds // 3600
                    return f"{hours} ч назад"
            elif diff.days == 1:
                return "вчера"
            elif diff.days < 7:
                return f"{diff.days} дн назад"
            else:
                return datetime_obj.strftime(Settings.DATE_FORMAT)
        
        return "неизвестно"


