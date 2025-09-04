# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[
        ('libvosk.dll', '.'),  # Добавляем libvosk.dll
        ('python312.dll', '.'),  # Добавляем python312.dll
    ],
    datas=[
        ('model', 'model'),  # Добавляем папку с моделью
    ],
    hiddenimports=[
        'vosk',
        'sounddevice',
        'pyperclip',
        'numpy',
        'customtkinter',
    ],
    hookspath=['.'],  # Используем hook-vosk.py из текущей директории
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='voice_to_clipboard',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='voice_to_clipboard',
)