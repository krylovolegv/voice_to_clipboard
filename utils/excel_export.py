import pandas as pd
import os
from datetime import datetime
from config.settings import Settings
import logging

logger = logging.getLogger(__name__)

class ExcelExporter:
    """Класс для экспорта данных в Excel формат"""
    
    def __init__(self):
        self.export_folder = Settings.ensure_export_folder()
    
    def export_messages_to_excel(self, messages, filename=None):
        """Экспорт сообщений в Excel файл"""
        try:
            if not messages:
                logger.warning("Нет сообщений для экспорта")
                return None
            
            # Создаем DataFrame из сообщений
            df = pd.DataFrame(messages)
            
            # Переименовываем колонки для удобства
            column_mapping = {
                'id': 'ID',
                'timestamp': 'Дата и время',
                'date': 'Дата',
                'time': 'Время',
                'message_text': 'Текст сообщения',
                'session_id': 'ID сессии',
                'created_at': 'Создано'
            }
            
            df = df.rename(columns=column_mapping)
            
            # Генерируем имя файла, если не указано
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{Settings.EXCEL_FILENAME_PREFIX}_{timestamp}.xlsx"
            
            # Полный путь к файлу
            file_path = os.path.join(self.export_folder, filename)
            
            # Создаем Excel writer с форматированием
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Сообщения', index=False)
                
                # Получаем рабочую книгу для форматирования
                workbook = writer.book
                worksheet = writer.sheets['Сообщения']
                
                # Автоматическая ширина колонок
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            logger.info(f"Данные успешно экспортированы в {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Ошибка экспорта в Excel: {e}")
            return None
    
    def export_statistics_to_excel(self, statistics, filename=None):
        """Экспорт статистики в Excel файл"""
        try:
            if not statistics:
                logger.warning("Нет статистики для экспорта")
                return None
            
            # Создаем DataFrame из статистики
            df = pd.DataFrame([statistics])
            
            # Генерируем имя файла, если не указано
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"statistics_{timestamp}.xlsx"
            
            # Полный путь к файлу
            file_path = os.path.join(self.export_folder, filename)
            
            # Экспортируем в Excel
            df.to_excel(file_path, sheet_name='Статистика', index=False)
            
            logger.info(f"Статистика успешно экспортирована в {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Ошибка экспорта статистики: {e}")
            return None
    
    def create_backup(self, messages, backup_name=None):
        """Создание резервной копии данных"""
        try:
            if not backup_name:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_name = f"backup_{timestamp}.xlsx"
            
            return self.export_messages_to_excel(messages, backup_name)
            
        except Exception as e:
            logger.error(f"Ошибка создания резервной копии: {e}")
            return None
    
    def get_export_folder(self):
        """Возвращает путь к папке экспорта"""
        return self.export_folder
    
    def list_exports(self):
        """Список всех экспортированных файлов"""
        try:
            files = []
            for file in os.listdir(self.export_folder):
                if file.endswith('.xlsx'):
                    file_path = os.path.join(self.export_folder, file)
                    file_stat = os.stat(file_path)
                    files.append({
                        'name': file,
                        'path': file_path,
                        'size': file_stat.st_size,
                        'created': datetime.fromtimestamp(file_stat.st_ctime)
                    })
            
            # Сортируем по дате создания (новые сначала)
            files.sort(key=lambda x: x['created'], reverse=True)
            return files
            
        except Exception as e:
            logger.error(f"Ошибка получения списка экспортов: {e}")
            return []
    
    def delete_export(self, filename):
        """Удаление экспортированного файла"""
        try:
            file_path = os.path.join(self.export_folder, filename)
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Файл {filename} удален")
                return True
            else:
                logger.warning(f"Файл {filename} не найден")
                return False
                
        except Exception as e:
            logger.error(f"Ошибка удаления файла {filename}: {e}")
            return False

