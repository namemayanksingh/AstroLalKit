Set-Location 'C:\Users\Mayank\Desktop\AstroLalKitab\backend'
Get-Process python -ErrorAction SilentlyContinue | Where-Object { .Path -like '*AstroLalKitab*' } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Process -FilePath 'C:\Users\Mayank\Desktop\AstroLalKitab\.venv\Scripts\python.exe' -ArgumentList 'app.py' -WorkingDirectory 'C:\Users\Mayank\Desktop\AstroLalKitab\backend' -WindowStyle Hidden
Start-Sleep -Seconds 3
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5057/api/health | Select-Object -ExpandProperty Content
