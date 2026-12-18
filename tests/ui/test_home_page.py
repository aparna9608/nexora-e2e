import pytest


@pytest.mark.ui
@pytest.mark.smoke
def test_home_page_loads(page, app_url):
    response = page.goto(app_url)
    assert response is not None
    assert response.status < 500
    # Replace this generic assertion with a stable AUT-specific data-testid
    # once the NEXORA frontend landing page is implemented.
    assert page.locator("body").is_visible()
