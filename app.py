import customtkinter as ctk
import vosk
import sounddevice as sd
import queue
import json
import pyperclip
import threading
import os
import sys
import uuid
import logging
from datetime import datetime

# Импорты из наших модулей
from config.settings import Settings
from utils.text_editor import EnhancedTextEditor
from utils.datetime_utils import DateTimeUtils
from utils.local_storage import LocalStorage

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('voice_app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# --- Функция для определения правильного пути к ресурсам ---
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

class VoiceAppPro:
    def __init__(self, root):
        self.root = root
        self.root.title(Settings.WINDOW_TITLE)
        self.root.geometry(Settings.GEOMETRY)

        self.is_recording = False
        self.q = queue.Queue()
        self.current_message_buffer = ""
        self.last_message_time = None
        
        # Инициализация компонентов
        self.local_storage = LocalStorage()
        
        # --- Проверка наличия модели ---
        MODEL_DIR = resource_path("model")
        if not os.path.exists(MODEL_DIR):
            self.display_model_error()
            return

        try:
            self.model = vosk.Model(MODEL_DIR)
            self.recognizer = vosk.KaldiRecognizer(self.model, Settings.SAMPLE_RATE)
        except Exception as e:
            self.display_error(f"Ошибка загрузки модели: {str(e)}")
            return

        # --- Создание GUI ---
        self.create_gui()
        
        # --- Привязка обработчика сохранения ---
        self.text_editor.save_text = self.save_to_local_storage

        # Трекер несохраненных строк текущей сессии (одна сессия — до нажатия "Сохранить")
        self.last_saved_lines_count = 0

    def create_gui(self):
        """Создание пользовательского интерфейса"""
        # Настраиваем сетку окна: текст сверху (растягивается), ниже статус и кнопки
        try:
            self.root.grid_rowconfigure(0, weight=1)
            self.root.grid_rowconfigure(1, weight=0)
            self.root.grid_rowconfigure(2, weight=0)
            self.root.grid_columnconfigure(0, weight=1)
        except Exception:
            pass

        # Создаем фрейм для текстового редактора
        text_frame = ctk.CTkFrame(self.root)
        text_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Создаем расширенный текстовый редактор
        self.text_editor = EnhancedTextEditor(text_frame)
        
        # Статус бар (над кнопками)
        self.status_label = ctk.CTkLabel(
            self.root, 
            text="Готов к работе", 
            font=("Roboto", 10)
        )
        self.status_label.grid(row=1, column=0, sticky="ew", padx=10)

        # Создаем фрейм для кнопок и фиксируем снизу
        self.button_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        self.button_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)

        # Кнопки управления записью
        self.record_button = ctk.CTkButton(
            self.button_frame, 
            text="🎤 Начать запись", 
            command=self.toggle_recording,
            fg_color="green",
            hover_color="darkgreen"
        )
        self.record_button.pack(side="left", padx=5)

        self.stop_button = ctk.CTkButton(
            self.button_frame, 
            text="⏹ Стоп", 
            command=self.stop_recording, 
            state="disabled",
            fg_color="red",
            hover_color="darkred"
        )
        self.stop_button.pack(side="left", padx=5)

        # Кнопки управления текстом
        self.copy_button = ctk.CTkButton(
            self.button_frame, 
            text="📋 Копировать", 
            command=self.copy_to_clipboard
        )
        self.copy_button.pack(side="left", padx=5)

        self.clear_button = ctk.CTkButton(
            self.button_frame, 
            text="🗑 Очистить", 
            command=self.clear_textbox
        )
        self.clear_button.pack(side="left", padx=5)

        # Кнопка сохранения (теперь сохраняет сразу в Excel)
        self.save_button = ctk.CTkButton(
            self.button_frame, 
            text="💾 Сохранить", 
            command=self.save_and_export,
            fg_color="blue",
            hover_color="darkblue"
        )
        self.save_button.pack(side="left", padx=5)

        # Кнопка управления сессиями
        self.sessions_button = ctk.CTkButton(
            self.button_frame, 
            text="📁 Сессии", 
            command=self.show_sessions_dialog
        )
        self.sessions_button.pack(side="left", padx=5)

        # Глобальные горячие клавиши (работают вне зависимости от фокуса)
        self.bind_global_shortcuts()
        
        # Привязываем клик по окну для фокуса на текстовом поле
        self.root.bind('<Button-1>', self.focus_text_widget)
        self.root.bind('<FocusIn>', self.focus_text_widget)

    def bind_global_shortcuts(self):
        """Глобальные бинды для Ctrl-сочетаний, пересылает в текстовый виджет"""
        widget = self.text_editor.get_widget()
        root = self.root
        
        # Привязываем к корневому окну с высоким приоритетом
        def _copy(e):
            widget.focus_set()
            widget.event_generate('<<Copy>>')
            return 'break'
        def _cut(e):
            widget.focus_set()
            widget.event_generate('<<Cut>>')
            return 'break'
        def _paste(e):
            widget.focus_set()
            widget.event_generate('<<Paste>>')
            return 'break'
        def _select_all(e):
            widget.focus_set()
            self.text_editor.select_all()
            return 'break'
        def _undo(e):
            widget.focus_set()
            self.text_editor.undo()
            return 'break'
        def _redo(e):
            widget.focus_set()
            self.text_editor.redo()
            return 'break'
        def _save(e):
            self.save_and_export()
            return 'break'
        def _find(e):
            widget.focus_set()
            self.text_editor.find_text()
            return 'break'
        def _replace(e):
            widget.focus_set()
            self.text_editor.replace_text()
            return 'break'

        # Привязываем с высоким приоритетом
        root.bind_class('*', '<Control-c>', _copy, add='+')
        root.bind_class('*', '<Control-x>', _cut, add='+')
        root.bind_class('*', '<Control-v>', _paste, add='+')
        root.bind_class('*', '<Control-a>', _select_all, add='+')
        root.bind_class('*', '<Control-z>', _undo, add='+')
        root.bind_class('*', '<Control-y>', _redo, add='+')
        root.bind_class('*', '<Control-s>', _save, add='+')
        root.bind_class('*', '<Control-f>', _find, add='+')
        root.bind_class('*', '<Control-h>', _replace, add='+')
        
        # Дополнительно привязываем к самому текстовому виджету
        widget.bind('<Control-c>', _copy, add='+')
        widget.bind('<Control-x>', _cut, add='+')
        widget.bind('<Control-v>', _paste, add='+')
        widget.bind('<Control-a>', _select_all, add='+')
        widget.bind('<Control-z>', _undo, add='+')
        widget.bind('<Control-y>', _redo, add='+')
        widget.bind('<Control-s>', _save, add='+')
        widget.bind('<Control-f>', _find, add='+')
        widget.bind('<Control-h>', _replace, add='+')

    def focus_text_widget(self, event=None):
        """Переводит фокус на текстовый виджет"""
        try:
            self.text_editor.get_widget().focus_set()
        except Exception:
            pass

    def update_status(self, message):
        """Обновление статусной строки"""
        self.status_label.configure(text=message)
        logger.info(f"Статус: {message}")

    def display_model_error(self):
        """Отображает сообщение об ошибке, если модель не найдена."""
        error_label = ctk.CTkLabel(
            self.root,
            text=f"Ошибка: Папка с моделью 'model' не найдена.\n"
                 f"Пожалуйста, скачайте модель Vosk и распакуйте ее в папку 'model'.\n"
                 f"Скачать можно с: https://alphacephei.com/vosk/models",
            font=Settings.FONT_SETTINGS,
            text_color="red",
            wraplength=550
        )
        error_label.pack(expand=True, padx=10, pady=10)
        
        exit_button = ctk.CTkButton(self.root, text="Выход", command=self.root.quit)
        exit_button.pack(pady=10)

    def display_error(self, message):
        """Отображает сообщение об ошибке."""
        error_label = ctk.CTkLabel(
            self.root,
            text=message,
            font=Settings.FONT_SETTINGS,
            text_color="red",
            wraplength=550
        )
        error_label.pack(expand=True, padx=10, pady=10)
        
        exit_button = ctk.CTkButton(self.root, text="Выход", command=self.root.quit)
        exit_button.pack(pady=10)

    def toggle_recording(self):
        """Переключение режима записи"""
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        """Начало записи"""
        self.is_recording = True
        self.record_button.configure(text="⏸ Пауза", fg_color="orange", hover_color="darkorange")
        self.stop_button.configure(state="normal")
        
        # Очищаем очередь перед началом новой записи
        with self.q.mutex:
            self.q.queue.clear()

        # Запускаем запись в отдельном потоке
        self.recording_thread = threading.Thread(target=self.record_audio)
        self.recording_thread.daemon = True
        self.recording_thread.start()

        # Запускаем обработку в главном потоке
        self.process_audio()
        
        self.update_status("Запись начата...")

    def stop_recording(self):
        """Остановка записи"""
        self.is_recording = False
        self.record_button.configure(text="🎤 Начать запись", fg_color="green", hover_color="darkgreen")
        self.stop_button.configure(state="disabled")
        
        # Сохраняем последнее сообщение если есть
        if self.current_message_buffer.strip():
            self.finalize_message()
        
        self.update_status("Запись остановлена")

    def record_audio(self):
        """Захватывает аудио с микрофона и кладет в очередь."""
        def callback(indata, frames, time, status):
            if status:
                logger.warning(f"Статус записи: {status}")
            self.q.put(bytes(indata))

        try:
            with sd.RawInputStream(
                samplerate=Settings.SAMPLE_RATE, 
                blocksize=Settings.BLOCK_SIZE, 
                dtype='int16', 
                channels=Settings.CHANNELS, 
                callback=callback
            ):
                while self.is_recording:
                    sd.sleep(100) # Пауза, чтобы не загружать процессор
        except Exception as e:
            logger.error(f"Ошибка записи аудио: {e}")

    def process_audio(self):
        """Обрабатывает аудио из очереди и обновляет текстбокс."""
        try:
            if not self.q.empty():
                data = self.q.get()
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    if result.get("text"):
                        self.handle_recognized_text(result['text'])

            if self.is_recording:
                self.root.after(100, self.process_audio) # Проверяем очередь каждые 100 мс
        except Exception as e:
            logger.error(f"Ошибка обработки аудио: {e}")
            if self.is_recording:
                self.root.after(100, self.process_audio)

    def handle_recognized_text(self, text):
        """Обработка распознанного текста"""
        current_time = datetime.now()
        
        # Проверяем, нужно ли добавить новое сообщение
        if self.should_start_new_message(current_time):
            # Завершаем предыдущее сообщение
            if self.current_message_buffer.strip():
                self.finalize_message()
            
            # Начинаем новое сообщение с датой и временем
            formatted_text = DateTimeUtils.format_datetime_with_text(text)
            self.current_message_buffer = formatted_text
            self.last_message_time = current_time
        else:
            # Добавляем к текущему сообщению
            self.current_message_buffer += " " + text
        
        # Вставляем текст в позицию курсора
        self.text_editor.insert_text_at_cursor(text + " ")

    def should_start_new_message(self, current_time):
        """Определяет, нужно ли начать новое сообщение"""
        if not self.last_message_time:
            return True
        
        # Если прошло больше 30 секунд, начинаем новое сообщение
        time_diff = (current_time - self.last_message_time).total_seconds()
        return time_diff > 30

    def finalize_message(self):
        """Завершает текущее сообщение"""
        if self.current_message_buffer.strip():
            # Добавляем перенос строки
            self.text_editor.insert_text_at_cursor("\n")
            logger.info(f"Завершено сообщение: {self.current_message_buffer[:50]}...")

    def copy_to_clipboard(self):
        """Копирование текста в буфер обмена"""
        text_to_copy = self.text_editor.get_text().strip()
        if text_to_copy:
            pyperclip.copy(text_to_copy)
            self.update_status("Текст скопирован в буфер обмена")
            logger.info("Текст скопирован в буфер обмена")
        else:
            self.update_status("Нет текста для копирования")

    def clear_textbox(self):
        """Очистка текстового поля"""
        self.text_editor.clear_text()
        self.current_message_buffer = ""
        self.last_message_time = None
        self.update_status("Текстовое поле очищено")
        logger.info("Текстовое поле очищено")

    def save_to_local_storage(self, event=None):
        """Сохранение текста в общий Excel (дневной лист) одной сессией: только новые строки с последнего сохранения"""
        try:
            text_content = self.text_editor.get_text().strip()
            if not text_content:
                self.update_status("Нет текста для сохранения")
                return False
            all_lines = [line.strip() for line in text_content.split('\n') if line.strip()]
            # Берем только новые строки с последнего сохранения
            new_lines = all_lines[self.last_saved_lines_count:]
            if not new_lines:
                self.update_status("Нет новых сообщений для сохранения")
                return False

            # Новый ID сессии для этой операции сохранения
            self.local_storage.clear_current_session()
            saved_count = 0
            for message in new_lines:
                if message and self.local_storage.add_message(message):
                    saved_count += 1
            if saved_count > 0:
                self.update_status(f"Сохранено {saved_count} сообщений в Excel")
                logger.info(f"Сохранено {saved_count} сообщений в Excel")
                # сдвигаем счетчик сохраненных строк до текущего конца
                self.last_saved_lines_count = len(all_lines)
                return True
            self.update_status("Ошибка сохранения")
            return False
        except Exception as e:
            self.update_status("Ошибка сохранения")
            logger.error(f"Ошибка сохранения: {e}")
            return False

    def save_and_export(self):
        """Единая кнопка сохранения: пишет прямо в общий Excel"""
        success = self.save_to_local_storage()
        if success:
            # Возвращаем путь к книге для информации
            path = self.local_storage.export_session_to_excel()
            if path:
                self.update_status(f"Сохранено в {os.path.basename(path)}")

    def show_sessions_dialog(self):
        """Показывает диалог управления сессиями"""
        sessions = self.local_storage.list_all_sessions()
        
        if not sessions:
            self.update_status("Нет сохраненных сессий")
            return
        
        # Создаем диалог
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Управление сессиями")
        dialog.geometry("600x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Заголовок
        title_label = ctk.CTkLabel(dialog, text="Сохраненные сессии:", font=("Roboto", 16, "bold"))
        title_label.pack(pady=10)
        
        # Список сессий
        sessions_frame = ctk.CTkScrollableFrame(dialog, width=550, height=300)
        sessions_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        for session in sessions:
            session_frame = ctk.CTkFrame(sessions_frame)
            session_frame.pack(fill="x", pady=2, padx=5)
            
            # Информация о сессии
            info_text = f"📁 {session['name']} | 📊 {session['message_count']} сообщений"
            info_label = ctk.CTkLabel(session_frame, text=info_text, font=("Roboto", 12))
            info_label.pack(side="left", padx=10, pady=5)
            
            # Кнопка просмотра
            view_button = ctk.CTkButton(
                session_frame, 
                text="👁 Посмотреть", 
                command=lambda s=session: self.view_session_in_excel(s),
                width=110
            )
            view_button.pack(side="right", padx=5, pady=5)
        
        # Кнопка закрытия
        close_button = ctk.CTkButton(dialog, text="Закрыть", command=dialog.destroy)
        close_button.pack(pady=10)

    def view_session_in_excel(self, session):
        """Открывает общий Excel файл и фокусирует пользователя на листе"""
        try:
            path = session.get('path') or self.local_storage.export_session_to_excel()
            if path and os.path.exists(path):
                # Открываем файл стандартным приложением ОС
                os.startfile(path)
                self.update_status(f"Открыт файл: {os.path.basename(path)} (лист {session['name']})")
            else:
                self.update_status("Файл Excel не найден")
        except Exception as e:
            self.update_status("Ошибка открытия Excel")
            logger.error(f"Ошибка открытия Excel: {e}")

if __name__ == "__main__":
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    app_root = ctk.CTk()
    app = VoiceAppPro(app_root)
    app_root.mainloop()