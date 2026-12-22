@echo off
REM Activates the virtual environment and starts the Django development server.
call venv\Scripts\activate.bat
python manage.py runserver
pause
