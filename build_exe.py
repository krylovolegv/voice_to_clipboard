#!/usr/bin/env python3
"""
Скрипт для создания .exe файла голосового блокнота
"""

import os
import sys
import subprocess
import shutil

def check_pyinstaller():
    """Проверяет, установлен ли PyInstaller"""
    try:
        import PyInstaller
        print("✅ PyInstaller уже установлен")
        return True
    except ImportError:
        print("❌ PyInstaller не установлен")
        return False

def install_pyinstaller():
    """Устанавливает PyInstaller"""
    print("📦 Установка PyInstaller...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller успешно установлен")
        return True
    except subprocess.CalledProcessError:
        print("❌ Ошибка установки PyInstaller")
        return False

def check_model_folder():
    """Проверяет наличие папки с моделью"""
    if not os.path.exists("model"):
        print("❌ Папка 'model' не найдена!")
        print("📥 Скачайте модель Vosk с https://alphacephei.com/vosk/models")
        print("📁 Распакуйте в папку 'model/' в корне проекта")
        return False
    
    model_files = os.listdir("model")
    if not model_files:
        print("❌ Папка 'model' пуста!")
        return False
    
    print(f"✅ Папка 'model' найдена, содержит {len(model_files)} файлов")
    return True

def build_exe():
    """Создает .exe файл"""
    print("🔨 Создание .exe файла...")
    
    # Команда для PyInstaller
    cmd = [
        "pyinstaller",
        "--onefile",                    # Один файл
        "--windowed",                   # Без консольного окна
        "--add-data", "model;model",    # Включаем папку с моделью
        "--name", "Голосовой блокнот Pro",
        "app.py"
    ]
    
    try:
        subprocess.check_call(cmd)
        print("✅ .exe файл успешно создан!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка создания .exe файла: {e}")
        return False

def cleanup():
    """Очищает временные файлы"""
    print("🧹 Очистка временных файлов...")
    
    # Удаляем папки build и __pycache__
    for folder in ["build", "__pycache__"]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print(f"✅ Удалена папка {folder}")
    
    # Удаляем .spec файл
    spec_file = "app.spec"
    if os.path.exists(spec_file):
        os.remove(spec_file)
        print(f"✅ Удален файл {spec_file}")

def main():
    """Основная функция"""
    print("🚀 Создание .exe файла для голосового блокнота Pro")
    print("=" * 60)
    
    # Проверяем PyInstaller
    if not check_pyinstaller():
        if not install_pyinstaller():
            print("❌ Не удалось установить PyInstaller")
            return 1
    
    # Проверяем папку с моделью
    if not check_model_folder():
        return 1
    
    # Создаем .exe файл
    if build_exe():
        print("\n🎉 .exe файл создан успешно!")
        print("📁 Файл находится в папке 'dist/'")
        print("🚀 Запустите 'Голосовой блокнот Pro.exe'")
        
        # Очищаем временные файлы
        cleanup()
        
        return 0
    else:
        print("\n❌ Не удалось создать .exe файл")
        return 1

if __name__ == "__main__":
    sys.exit(main())


