$pythonPath = "C:\Users\user\Documents\GitHub\voice_to_clipboard\.venv\Scripts\python.exe"
$appPath = "C:\Users\user\Documents\GitHub\voice_to_clipboard\app.py"
Start-Process -FilePath $pythonPath -ArgumentList $appPath -WindowStyle Hidden