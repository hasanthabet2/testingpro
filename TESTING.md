# Pytest Testing Guide

## Test scope

The test suite is kept separate from the Django application code. It covers the
functional requirements through:

- equivalent partition testing;
- boundary value testing;
- service-level and Django integration testing;
- role authorization and login redirect testing;
- statement and branch coverage.

## Run tests

Activate the existing virtual environment, install dependencies, and run:

```bat
venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pytest tests -q
```

## Run coverage

```bat
python -m pytest tests -q --cov=accounts --cov=members --cov=memberships --cov=gym_management --cov-report=term-missing --cov-report=html
```

The HTML report is written to `htmlcov/index.html`.

Coverage configuration excludes migrations and WSGI/ASGI entry points. It uses
branch coverage to report statement and branch execution separately.
