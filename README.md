# Gym Membership Management System

A Django application for member accounts, database-backed membership plans,
renewals, membership history, and role-specific dashboards.

The 22 functional requirements are documented in English and Gherkin syntax in
[Functional_Requirements.md](Functional_Requirements.md).

## Requirements

- Python 3.10 or newer
- Dependencies listed in `requirements.txt`

## Setup

Create and activate a virtual environment:

```bat
python -m venv venv
venv\Scripts\activate
```

On macOS or Linux, activate it with `source venv/bin/activate` instead. Then run:

```console
python -m pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Use `cp .env.example .env` instead of `copy` on macOS or Linux. Set a private
`SECRET_KEY` in `.env` before deployment. During local development only, a
temporary in-memory key is generated when the value is blank.

The migration process creates the Monthly, Quarterly, Semi-Annual, and Annual
membership plans automatically. Both administrators and members sign in at
<http://127.0.0.1:8000/accounts/login/>.

Windows users can run `setup.bat` for initial setup and `run.bat` afterward.

## Verification

```console
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
```

## Project structure

```text
accounts/                   Shared login, lockout, password management
members/                    Member management, validators, dashboards
memberships/                Plans, expiration, renewals, history
gym_management/             Django settings and entry points
templates/                  Bootstrap-based Django templates
static/                     Stylesheet and clipboard script
Functional_Requirements.md  22 Gherkin requirements
```
