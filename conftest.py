from __future__ import annotations

import json
from pathlib import Path
from typing import Generator

import allure
import psycopg
import pytest
from playwright.sync_api import APIRequestContext, Browser, BrowserContext, Page, Playwright

from config.settings import settings


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "api: API tests")
    config.addinivalue_line("markers", "ui: browser UI tests")
    config.addinivalue_line("markers", "database: direct PostgreSQL verification")


@pytest.fixture(scope="session")
def app_url() -> str:
    return settings.base_url.rstrip("/")


@pytest.fixture(scope="session")
def api_url() -> str:
    return settings.api_base_url.rstrip("/")


@pytest.fixture(scope="session")
def browser_type_name() -> str:
    # Chromium is the selected initial browser strategy.
    return "chromium"


@pytest.fixture(scope="session")
def browser(playwright: Playwright) -> Generator[Browser, None, None]:
    browser = playwright.chromium.launch(
        headless=settings.headless,
        slow_mo=settings.slow_mo_ms,
    )
    yield browser
    browser.close()


@pytest.fixture
def context(browser: Browser) -> Generator[BrowserContext, None, None]:
    context = browser.new_context(
        viewport={"width": 1440, "height": 900},
        ignore_https_errors=False,
    )
    yield context
    context.close()


@pytest.fixture
def page(context: BrowserContext) -> Generator[Page, None, None]:
    page = context.new_page()
    page.set_default_timeout(settings.default_timeout_ms)
    yield page


@pytest.fixture(scope="session")
def api_context(playwright: Playwright) -> Generator[APIRequestContext, None, None]:
    request = playwright.request.new_context(
        base_url=settings.api_base_url.rstrip("/"),
        extra_http_headers={"Accept": "application/json"},
        timeout=settings.default_timeout_ms,
    )
    yield request
    request.dispose()


@pytest.fixture
def db_connection() -> Generator[psycopg.Connection, None, None]:
    """Direct DB access for assertions. Use only against a dedicated test DB."""
    conn = psycopg.connect(settings.database_url)
    try:
        yield conn
    finally:
        conn.rollback()
        conn.close()


@pytest.fixture
def customer_credentials() -> dict[str, str]:
    return {
        "email": settings.customer_email,
        "password": settings.customer_password,
    }


@pytest.fixture
def admin_credentials() -> dict[str, str]:
    return {
        "email": settings.admin_email,
        "password": settings.admin_password,
    }


@pytest.fixture
def authenticated_context(
    browser: Browser,
    api_context: APIRequestContext,
    app_url: str,
    customer_credentials: dict[str, str],
) -> Generator[BrowserContext, None, None]:
    """
    Authenticate via API, then transfer browser-compatible cookies to a new
    context. This assumes the AUT sets its access/refresh credentials as cookies.
    Adapt the login endpoint and response contract to the implemented API.
    """
    response = api_context.post(
        "/auth/login",
        data=customer_credentials,
    )
    assert response.ok, (
        f"Login setup failed: HTTP {response.status}; "
        "check seeded credentials and the /auth/login contract."
    )

    # APIRequestContext shares its cookie jar with Playwright's browser only
    # when explicitly imported. storage_state() captures its cookies.
    state = api_context.storage_state()
    context = browser.new_context(
        base_url=app_url,
        storage_state=state,
        viewport={"width": 1440, "height": 900},
    )
    yield context
    context.close()


@pytest.fixture
def authenticated_page(
    authenticated_context: BrowserContext,
) -> Generator[Page, None, None]:
    page = authenticated_context.new_page()
    page.set_default_timeout(settings.default_timeout_ms)
    yield page
    page.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page") or item.funcargs.get("authenticated_page")
        if page:
            try:
                allure.attach(
                    page.screenshot(full_page=True),
                    name="failure-screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception:
                # Preserve the original test failure if screenshot capture fails.
                pass
