import psycopg2
import psycopg2.extras
from datetime import datetime
import logging
from config.settings import Settings

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseConnection:
    """Класс для работы с базой данных PostgreSQL"""
    
    def __init__(self):
        self.connection = None
        self.cursor = None
    
    def connect(self):
        """Подключение к базе данных"""
        try:
            self.connection = psycopg2.connect(
                host=Settings.DB_HOST,
                port=Settings.DB_PORT,
                database=Settings.DB_NAME,
                user=Settings.DB_USER,
                password=Settings.DB_PASSWORD
            )
            self.cursor = self.connection.cursor(cursor_factory=psycopg2.extras.DictCursor)
            logger.info("Успешное подключение к базе данных")
            return True
        except Exception as e:
            logger.error(f"Ошибка подключения к базе данных: {e}")
            return False
    
    def disconnect(self):
        """Отключение от базы данных"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        logger.info("Отключение от базы данных")
    
    def create_tables(self):
        """Создание таблиц в базе данных"""
        try:
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS voice_messages (
                id SERIAL PRIMARY KEY,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date DATE DEFAULT CURRENT_DATE,
                time TIME DEFAULT CURRENT_TIME,
                message_text TEXT NOT NULL,
                session_id VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE INDEX IF NOT EXISTS idx_timestamp ON voice_messages(timestamp);
            CREATE INDEX IF NOT EXISTS idx_session_id ON voice_messages(session_id);
            """
            
            self.cursor.execute(create_table_sql)
            self.connection.commit()
            logger.info("Таблицы успешно созданы")
            return True
        except Exception as e:
            logger.error(f"Ошибка создания таблиц: {e}")
            return False
    
    def insert_message(self, message_text, session_id=None):
        """Вставка нового сообщения в базу данных"""
        try:
            insert_sql = """
            INSERT INTO voice_messages (timestamp, date, time, message_text, session_id)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            """
            
            current_datetime = datetime.now()
            self.cursor.execute(insert_sql, (
                current_datetime,
                current_datetime.date(),
                current_datetime.time(),
                message_text,
                session_id
            ))
            
            message_id = self.cursor.fetchone()[0]
            self.connection.commit()
            logger.info(f"Сообщение сохранено с ID: {message_id}")
            return message_id
        except Exception as e:
            logger.error(f"Ошибка вставки сообщения: {e}")
            self.connection.rollback()
            return None
    
    def get_all_messages(self, session_id=None):
        """Получение всех сообщений из базы данных"""
        try:
            if session_id:
                select_sql = """
                SELECT * FROM voice_messages 
                WHERE session_id = %s 
                ORDER BY timestamp DESC
                """
                self.cursor.execute(select_sql, (session_id,))
            else:
                select_sql = """
                SELECT * FROM voice_messages 
                ORDER BY timestamp DESC
                """
                self.cursor.execute(select_sql)
            
            messages = self.cursor.fetchall()
            return [dict(message) for message in messages]
        except Exception as e:
            logger.error(f"Ошибка получения сообщений: {e}")
            return []
    
    def get_messages_by_date_range(self, start_date, end_date, session_id=None):
        """Получение сообщений за определенный период"""
        try:
            if session_id:
                select_sql = """
                SELECT * FROM voice_messages 
                WHERE date BETWEEN %s AND %s AND session_id = %s
                ORDER BY timestamp DESC
                """
                self.cursor.execute(select_sql, (start_date, end_date, session_id))
            else:
                select_sql = """
                SELECT * FROM voice_messages 
                WHERE date BETWEEN %s AND %s
                ORDER BY timestamp DESC
                """
                self.cursor.execute(select_sql, (start_date, end_date))
            
            messages = self.cursor.fetchall()
            return [dict(message) for message in messages]
        except Exception as e:
            logger.error(f"Ошибка получения сообщений по датам: {e}")
            return []
    
    def delete_message(self, message_id):
        """Удаление сообщения по ID"""
        try:
            delete_sql = "DELETE FROM voice_messages WHERE id = %s"
            self.cursor.execute(delete_sql, (message_id,))
            self.connection.commit()
            logger.info(f"Сообщение с ID {message_id} удалено")
            return True
        except Exception as e:
            logger.error(f"Ошибка удаления сообщения: {e}")
            self.connection.rollback()
            return False
    
    def get_statistics(self):
        """Получение статистики по сообщениям"""
        try:
            stats_sql = """
            SELECT 
                COUNT(*) as total_messages,
                COUNT(DISTINCT session_id) as total_sessions,
                MIN(timestamp) as first_message,
                MAX(timestamp) as last_message
            FROM voice_messages
            """
            self.cursor.execute(stats_sql)
            stats = self.cursor.fetchone()
            return dict(stats)
        except Exception as e:
            logger.error(f"Ошибка получения статистики: {e}")
            return {}
    
    def __enter__(self):
        """Контекстный менеджер для подключения"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Автоматическое закрытие соединения"""
        self.disconnect()

