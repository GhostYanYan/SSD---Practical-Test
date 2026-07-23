from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

BASE_URL = "http://localhost:5000"


def get_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(options=options)


def test_ui_valid_search_reaches_result_page():
    driver = get_driver()
    try:
        driver.get(BASE_URL + "/")
        driver.find_element(By.ID, "q").send_keys("uitest123")
        driver.find_element(By.TAG_NAME, "button").click()
        assert "uitest123" in driver.page_source
        assert "/search" in driver.current_url
    finally:
        driver.quit()


def test_ui_attack_payload_blocked_by_frontend_validation():
    driver = get_driver()
    try:
        driver.get(BASE_URL + "/")
        driver.find_element(By.ID, "q").send_keys("<script>alert(1)</script>")
        driver.find_element(By.TAG_NAME, "button").click()

        # Frontend validation blocks submission and shows a JS alert
        alert = driver.switch_to.alert
        assert "Invalid search term" in alert.text
        alert.accept()

        # Should never have navigated away from the home page
        assert driver.current_url.rstrip("/") == BASE_URL
    finally:
        driver.quit()
