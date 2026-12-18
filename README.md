# NEXORA E2E Automation

Independent Python + Playwright automation framework for the NEXORA Commerce application.

## 1. Prerequisites

- Python 3.11+
- Docker Desktop (for the NEXORA app and PostgreSQL)
- NEXORA Commerce running locally at `http://localhost:8000`
- A dedicated local/test PostgreSQL database

## 2. Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pydantic-settings
playwright install chromium
Copy-Item .env.example .env
```

`pydantic-settings` is required by `config/settings.py`; install it with the command above or add it to requirements.txt.

Edit `.env` to match the AUT and its seeded development accounts. Never point tests at production.

## 3. Run tests

```powershell
pytest -m smoke
pytest -m api
pytest -m ui
pytest
```

## 4. Allure reporting

```powershell
pytest --alluredir=allure-results
allure serve allure-results
```

Install the Allure command-line tool separately to use `allure serve`.

## 5. Framework principles

- Tests call the application over HTTP or through a real browser.
- PostgreSQL is used for independent read-only assertions where possible.
- Do not import application Python modules into this repository.
- Use `data-testid` selectors for stable UI automation.
- Keep credentials in `.env`; do not commit `.env` or `.auth/`.
- Use isolated test data and deterministic cleanup.
- Run database tests only against a disposable/dedicated test database.

## 6. Authentication fixture adaptation

`authenticated_context` demonstrates API login followed by Playwright cookie-state reuse.
The exact `/auth/login` payload and cookie contract must match the NEXORA backend.
If login returns a bearer token rather than cookies, store the token in an API header and
use the application's supported browser authentication mechanism. Do not place tokens
in source control or attach them to Allure reports.

## 7. Current starter scope

This initial foundation includes configuration, Chromium browser lifecycle, isolated
contexts/pages, API request context, PostgreSQL connection fixture, credential fixtures,
API/UI smoke examples and failure screenshots. Feature clients, page objects, database
assertions and CI will be added as the AUT endpoints and UI contracts are finalized.

## NEXORA ecosystem

This repository contains the independent test automation framework. The application under test is maintained separately in `nexora-commerce`. Tests should interact with it through HTTP APIs, a real browser, and read-only database assertions; do not import application modules.
