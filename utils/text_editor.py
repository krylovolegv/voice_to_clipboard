import tkinter as tk
from tkinter import messagebox
import pyperclip
import logging
from config.settings import Settings

logger = logging.getLogger(__name__)

class EnhancedTextEditor:
    """Расширенный текстовый редактор с поддержкой клавиатурных сокращений"""
    
    def __init__(self, parent):
        self.parent = parent
        self.text_widget = None
        self.undo_stack = []
        self.redo_stack = []
        self.max_undo_steps = 50
        self.cursor_position = "1.0"
        self.selection_range = None
        
        self.create_text_widget()
        self.bind_shortcuts()
    
    def create_text_widget(self):
        """Создание текстового виджета"""
        self.text_widget = tk.Text(
            self.parent,
            font=Settings.FONT_SETTINGS,
            wrap="word",
            undo=True,
            maxundo=0  # Отключаем встроенный undo для кастомной реализации
        )
        
        # Настройка прокрутки
        scrollbar = tk.Scrollbar(self.parent, orient="vertical", command=self.text_widget.yview)
        self.text_widget.configure(yscrollcommand=scrollbar.set)
        
        # Размещение виджетов
        self.text_widget.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        # Фокус на текстовом поле для работы горячих клавиш
        try:
            self.text_widget.focus_set()
        except Exception:
            pass
        
        # Привязка событий
        self.text_widget.bind('<Key>', self.on_text_change)
        self.text_widget.bind('<Button-1>', self.on_cursor_move)
        self.text_widget.bind('<KeyRelease>', self.on_cursor_move)
    
    def bind_shortcuts(self):
        """Привязка клавиатурных сокращений"""
        self.text_widget.bind('<Control-z>', self.undo)
        self.text_widget.bind('<Control-y>', self.redo)
        self.text_widget.bind('<Control-x>', self.cut)
        self.text_widget.bind('<Control-c>', self.copy)
        self.text_widget.bind('<Control-v>', self.paste)
        self.text_widget.bind('<Control-a>', self.select_all)
        self.text_widget.bind('<Control-f>', self.find_text)
        self.text_widget.bind('<Control-h>', self.replace_text)
        self.text_widget.bind('<Control-s>', self.save_text)

    
    def on_text_change(self, event):
        """Обработка изменения текста"""
        # Сохраняем состояние для undo
        self.save_state()
        
        # Обновляем позицию курсора
        self.cursor_position = self.text_widget.index(tk.INSERT)
        
        # Очищаем redo stack при новом изменении
        self.redo_stack.clear()
    
    def on_cursor_move(self, event):
        """Обработка перемещения курсора"""
        self.cursor_position = self.text_widget.index(tk.INSERT)
        
        # Сохраняем выделение
        try:
            selection = self.text_widget.tag_ranges(tk.SEL)
            if selection:
                self.selection_range = (selection[0], selection[1])
            else:
                self.selection_range = None
        except:
            self.selection_range = None
    
    def save_state(self):
        """Сохранение состояния текста для undo"""
        current_text = self.text_widget.get("1.0", tk.END)
        current_cursor = self.text_widget.index(tk.INSERT)
        
        state = {
            'text': current_text,
            'cursor': current_cursor,
            'selection': self.selection_range
        }
        
        self.undo_stack.append(state)
        
        # Ограничиваем размер стека
        if len(self.undo_stack) > self.max_undo_steps:
            self.undo_stack.pop(0)
    
    def undo(self, event=None):
        """Отмена последнего действия"""
        if len(self.undo_stack) > 1:  # Оставляем текущее состояние
            # Сохраняем текущее состояние в redo
            current_state = {
                'text': self.text_widget.get("1.0", tk.END),
                'cursor': self.text_widget.index(tk.INSERT),
                'selection': self.selection_range
            }
            self.redo_stack.append(current_state)
            
            # Восстанавливаем предыдущее состояние
            previous_state = self.undo_stack.pop()
            self.restore_state(previous_state)
            
            logger.info("Выполнена отмена действия")
        return 'break'
    
    def redo(self, event=None):
        """Повтор отмененного действия"""
        if self.redo_stack:
            # Сохраняем текущее состояние в undo
            current_state = {
                'text': self.text_widget.get("1.0", tk.END),
                'cursor': self.text_widget.index(tk.INSERT),
                'selection': self.selection_range
            }
            self.undo_stack.append(current_state)
            
            # Восстанавливаем состояние из redo
            redo_state = self.redo_stack.pop()
            self.restore_state(redo_state)
            
            logger.info("Выполнен повтор действия")
        return 'break'
    
    def restore_state(self, state):
        """Восстановление состояния текста"""
        self.text_widget.delete("1.0", tk.END)
        self.text_widget.insert("1.0", state['text'])
        
        # Восстанавливаем позицию курсора
        try:
            self.text_widget.mark_set(tk.INSERT, state['cursor'])
            self.cursor_position = state['cursor']
        except:
            pass
        
        # Восстанавливаем выделение
        if state.get('selection'):
            try:
                self.text_widget.tag_remove(tk.SEL, "1.0", tk.END)
                self.text_widget.tag_add(tk.SEL, state['selection'][0], state['selection'][1])
                self.selection_range = state['selection']
            except:
                pass
    
    def cut(self, event=None):
        """Вырезание выделенного текста"""
        try:
            self.text_widget.event_generate('<<Cut>>')
            logger.info("Текст вырезан")
        except tk.TclError:
            logger.warning("Нет выделенного текста для вырезания")
        return 'break'
    
    def copy(self, event=None):
        """Копирование выделенного текста"""
        try:
            self.text_widget.event_generate('<<Copy>>')
            logger.info("Текст скопирован")
        except tk.TclError:
            logger.warning("Нет выделенного текста для копирования")
        return 'break'
    
    def paste(self, event=None):
        """Вставка текста из буфера обмена"""
        try:
            self.text_widget.event_generate('<<Paste>>')
            logger.info("Текст вставлен")
        except Exception as e:
            logger.error(f"Ошибка вставки текста: {e}")
        return 'break'
    
    def select_all(self, event=None):
        """Выделение всего текста"""
        self.text_widget.tag_add(tk.SEL, "1.0", tk.END)
        self.text_widget.mark_set(tk.INSERT, "1.0")
        logger.info("Весь текст выделен")
        return 'break'
    
    def find_text(self, event=None):
        """Поиск текста"""
        # Создаем диалог поиска
        self.create_find_dialog()
        return 'break'
    
    def replace_text(self, event=None):
        """Замена текста"""
        # Создаем диалог замены
        self.create_replace_dialog()
        return 'break'
    
    def save_text(self, event=None):
        """Сохранение текста"""
        # Этот метод будет переопределен в основном приложении
        logger.info("Запрос на сохранение текста")
        return 'break'
    
    def create_find_dialog(self):
        """Создание диалога поиска"""
        find_window = tk.Toplevel(self.parent)
        find_window.title("Поиск")
        find_window.geometry("300x150")
        find_window.transient(self.parent)
        find_window.grab_set()
        
        # Поле поиска
        tk.Label(find_window, text="Найти:").pack(pady=5)
        find_entry = tk.Entry(find_window, width=30)
        find_entry.pack(pady=5)
        find_entry.focus()
        
        # Кнопки
        button_frame = tk.Frame(find_window)
        button_frame.pack(pady=10)
        
        def find_next():
            search_text = find_entry.get()
            if search_text:
                self.find_in_text(search_text)
        
        def find_prev():
            search_text = find_entry.get()
            if search_text:
                self.find_in_text(search_text, reverse=True)
        
        tk.Button(button_frame, text="Найти далее", command=find_next).pack(side="left", padx=5)
        tk.Button(button_frame, text="Найти назад", command=find_prev).pack(side="left", padx=5)
        tk.Button(button_frame, text="Закрыть", command=find_window.destroy).pack(side="left", padx=5)
        
        # Привязка Enter к поиску
        find_entry.bind('<Return>', lambda e: find_next())
    
    def create_replace_dialog(self):
        """Создание диалога замены"""
        replace_window = tk.Toplevel(self.parent)
        replace_window.title("Заменить")
        replace_window.geometry("300x200")
        replace_window.transient(self.parent)
        replace_window.grab_set()
        
        # Поле поиска
        tk.Label(replace_window, text="Найти:").pack(pady=5)
        find_entry = tk.Entry(replace_window, width=30)
        find_entry.pack(pady=5)
        
        # Поле замены
        tk.Label(replace_window, text="Заменить на:").pack(pady=5)
        replace_entry = tk.Entry(replace_window, width=30)
        replace_entry.pack(pady=5)
        
        # Кнопки
        button_frame = tk.Frame(replace_window)
        button_frame.pack(pady=10)
        
        def replace_next():
            search_text = find_entry.get()
            replace_text = replace_entry.get()
            if search_text:
                self.replace_in_text(search_text, replace_text)
        
        def replace_all():
            search_text = find_entry.get()
            replace_text = replace_entry.get()
            if search_text:
                self.replace_all_in_text(search_text, replace_text)
        
        tk.Button(button_frame, text="Заменить", command=replace_next).pack(side="left", padx=5)
        tk.Button(button_frame, text="Заменить все", command=replace_all).pack(side="left", padx=5)
        tk.Button(button_frame, text="Закрыть", command=replace_window.destroy).pack(side="left", padx=5)
    
    def find_in_text(self, search_text, reverse=False):
        """Поиск текста в виджете"""
        try:
            # Убираем предыдущее выделение
            self.text_widget.tag_remove(tk.SEL, "1.0", tk.END)
            
            # Ищем текст
            if reverse:
                pos = self.text_widget.search(search_text, tk.INSERT, backwards=True)
            else:
                pos = self.text_widget.search(search_text, tk.INSERT)
            
            if pos:
                # Выделяем найденный текст
                end_pos = f"{pos}+{len(search_text)}c"
                self.text_widget.tag_add(tk.SEL, pos, end_pos)
                self.text_widget.see(pos)
                self.text_widget.mark_set(tk.INSERT, end_pos)
                logger.info(f"Найден текст: {search_text}")
            else:
                messagebox.showinfo("Поиск", "Текст не найден")
                
        except Exception as e:
            logger.error(f"Ошибка поиска: {e}")
    
    def replace_in_text(self, search_text, replace_text):
        """Замена текста"""
        try:
            # Ищем текущее выделение
            try:
                sel_start = self.text_widget.index(tk.SEL_FIRST)
                sel_end = self.text_widget.index(tk.SEL_LAST)
                selected = self.text_widget.get(sel_start, sel_end)
                
                if selected == search_text:
                    # Заменяем выделенный текст
                    self.text_widget.delete(sel_start, sel_end)
                    self.text_widget.insert(sel_start, replace_text)
                    logger.info(f"Заменен текст: {search_text} -> {replace_text}")
                    return
            except tk.TclError:
                pass
            
            # Если нет выделения или оно не совпадает, ищем следующий
            self.find_in_text(search_text)
            
        except Exception as e:
            logger.error(f"Ошибка замены: {e}")
    
    def replace_all_in_text(self, search_text, replace_text):
        """Замена всех вхождений текста"""
        try:
            content = self.text_widget.get("1.0", tk.END)
            new_content = content.replace(search_text, replace_text)
            
            if new_content != content:
                self.text_widget.delete("1.0", tk.END)
                self.text_widget.insert("1.0", new_content)
                logger.info(f"Заменены все вхождения: {search_text} -> {replace_text}")
                messagebox.showinfo("Замена", f"Заменено {content.count(search_text)} вхождений")
            else:
                messagebox.showinfo("Замена", "Текст не найден")
                
        except Exception as e:
            logger.error(f"Ошибка массовой замены: {e}")
    
    def insert_text_at_cursor(self, text):
        """Вставка текста в позицию курсора"""
        try:
            self.text_widget.insert(tk.INSERT, text)
            # Перемещаем курсор в конец вставленного текста
            new_pos = f"{tk.INSERT}+{len(text)}c"
            self.text_widget.mark_set(tk.INSERT, new_pos)
            self.text_widget.see(tk.INSERT)
            logger.info(f"Текст вставлен в позицию курсора: {text[:50]}...")
        except Exception as e:
            logger.error(f"Ошибка вставки текста: {e}")
    
    def get_text(self):
        """Получение всего текста"""
        return self.text_widget.get("1.0", tk.END)
    
    def set_text(self, text):
        """Установка текста"""
        self.text_widget.delete("1.0", tk.END)
        self.text_widget.insert("1.0", text)
    
    def clear_text(self):
        """Очистка текста"""
        self.text_widget.delete("1.0", tk.END)
        self.undo_stack.clear()
        self.redo_stack.clear()
    
    def get_widget(self):
        """Возвращает текстовый виджет"""
        return self.text_widget

