from PyInstaller.utils.hooks import collect_dynamic_libs, collect_data_files

# Собираем все динамические библиотеки для vosk
binaries = collect_dynamic_libs('vosk')

# Собираем данные для vosk (модели)
datas = collect_data_files('vosk')
