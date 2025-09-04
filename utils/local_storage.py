import pandas as pd
import os
from datetime import datetime
from config.settings import Settings
import logging

logger = logging.getLogger(__name__)

class LocalStorage:
    """Класс для локального хранения данных в одном Excel файле с ежедневными вкладками"""
    
    def __init__(self):
        self.export_folder = Settings.ensure_export_folder()
        # Единый файл для всех записей
        self.daily_book_path = os.path.join(self.export_folder, 'voice_log.xlsx')
        # Текущий ID сессии (для отметки строк)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    def _today_sheet_name(self):
        """Имя вкладки для текущего дня (YYYY-MM-DD)"""
        return datetime.now().strftime('%Y-%m-%d')

    def _ensure_book_and_sheet(self):
        """Гарантирует наличие книги и листа на сегодня с нужными колонками"""
        columns = [
            'ID',
            'Время',
            'Текст сообщения',
            'ID сессии'
        ]
        sheet_name = self._today_sheet_name()
        try:
            if os.path.exists(self.daily_book_path):
                try:
                    # Проверяем существование листа
                    existing = pd.ExcelFile(self.daily_book_path)
                    if sheet_name not in existing.sheet_names:
                        # Добавляем пустой лист с заголовками
                        df = pd.DataFrame(columns=columns)
                        with pd.ExcelWriter(self.daily_book_path, engine='openpyxl', mode='a', if_sheet_exists='overlay') as writer:
                            df.to_excel(writer, sheet_name=sheet_name, index=False)
                except Exception:
                    # Если файл поврежден — пересоздаем
                    df = pd.DataFrame(columns=columns)
                    with pd.ExcelWriter(self.daily_book_path, engine='openpyxl') as writer:
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
            else:
                # Создаем новую книгу с листом за сегодня
                df = pd.DataFrame(columns=columns)
                with pd.ExcelWriter(self.daily_book_path, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
        except Exception as e:
            logger.error(f"Ошибка инициализации книги: {e}")

    def add_message(self, message_text):
        """Добавляет новое сообщение в дневной лист общего Excel"""
        try:
            self._ensure_book_and_sheet()
            sheet_name = self._today_sheet_name()

            # Читаем текущий лист (может быть пустым)
            try:
                df = pd.read_excel(self.daily_book_path, sheet_name=sheet_name)
            except Exception:
                df = pd.DataFrame(columns=['ID', 'Время', 'Текст сообщения', 'ID сессии'])

            current_time = datetime.now()
            new_row = {
                'ID': (len(df) + 1) if not df.empty else 1,
                'Время': current_time.strftime(Settings.TIME_FORMAT),
                'Текст сообщения': message_text,
                'ID сессии': self.session_id
            }

            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

            # Перезаписываем лист целиком (надежнее для широкой совместимости)
            with pd.ExcelWriter(self.daily_book_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name=sheet_name, index=False)

            logger.info(f"Сообщение добавлено в {os.path.basename(self.daily_book_path)}::{sheet_name}")
            return True

        except Exception as e:
            logger.error(f"Ошибка добавления сообщения: {e}")
            return False

    def get_all_messages(self):
        """Получает все сообщения за сегодня"""
        try:
            if not os.path.exists(self.daily_book_path):
                return []
            sheet_name = self._today_sheet_name()
            try:
                df = pd.read_excel(self.daily_book_path, sheet_name=sheet_name)
            except Exception:
                return []
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Ошибка получения сообщений: {e}")
            return []

    def export_session_to_excel(self, filename=None):
        """Совместимость: возвращает путь к общей книге (экспорт не требуется)"""
        try:
            self._ensure_book_and_sheet()
            return self.daily_book_path
        except Exception as e:
            logger.error(f"Ошибка доступа к книге: {e}")
            return None

    def get_session_statistics(self):
        """Получает статистику по текущим записям"""
        try:
            messages = self.get_all_messages()
            if not messages:
                return {
                    'total_messages': 0,
                    'session_id': self.session_id,
                    'first_message': None,
                    'last_message': None
                }
            return {
                'total_messages': len(messages),
                'session_id': self.session_id,
                'first_message': messages[0]['Время'] if messages else None,
                'last_message': messages[-1]['Время'] if messages else None
            }
        except Exception as e:
            logger.error(f"Ошибка получения статистики: {e}")
            return {}

    def list_all_sessions(self):
        """Список дневных листов в общей книге (как «сессии» по датам)"""
        try:
            if not os.path.exists(self.daily_book_path):
                return []
            xls = pd.ExcelFile(self.daily_book_path)
            sessions = []
            for sheet in xls.sheet_names:
                try:
                    df = pd.read_excel(self.daily_book_path, sheet_name=sheet)
                    message_count = len(df)
                except Exception:
                    message_count = 0
                sessions.append({
                    'name': sheet,
                    'path': self.daily_book_path,
                    'size': os.path.getsize(self.daily_book_path),
                    'created': datetime.now(),
                    'message_count': message_count
                })
            sessions.sort(key=lambda x: x['name'], reverse=True)
            return sessions
        except Exception as e:
            logger.error(f"Ошибка получения списка листов: {e}")
            return []

    def load_session(self, session_name):
        """Логическая загрузка: меняет активный день (лист) через имя листа"""
        try:
            # Новое логическое начало сессии
            self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            if not os.path.exists(self.daily_book_path):
                return False
            xls = pd.ExcelFile(self.daily_book_path)
            if session_name in xls.sheet_names:
                return True
            return False
        except Exception as e:
            logger.error(f"Ошибка смены листа: {e}")
            return False

    def get_export_folder(self):
        """Возвращает путь к папке экспорта"""
        return self.export_folder

    def clear_current_session(self):
        """Начинает новую логическую сессию (ID сессии)"""
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        logger.info("Начата новая логическая сессия")

