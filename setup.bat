@echo off
REM Creates a virtual environment, installs dependencies, and prepares the database.
echo === Gym Membership Management System: Setup ===

python -m venv venv
call venv\Scripts\activate.bat

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if not exist ".env" copy .env.example .env

python manage.py migrate

echo.
echo Setup complete.
echo Run run.bat to start the server, or create an admin account with:
echo     venv\Scripts\python manage.py createsuperuser
pause
