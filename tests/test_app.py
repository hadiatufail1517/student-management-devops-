import os
import uuid
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

BASE_URL = os.getenv("APP_URL", "http://student-app:5000")


@pytest.fixture
def driver():
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    service = Service("/usr/bin/chromedriver")
    browser = webdriver.Chrome(service=service, options=options)
    browser.implicitly_wait(10)

    yield browser

    browser.quit()


def test_homepage(driver):
    driver.get(BASE_URL)

    assert "Student Management System" in driver.title
    assert driver.find_element(By.ID, "name").is_displayed()
    assert driver.find_element(By.ID, "registration").is_displayed()
    assert driver.find_element(By.ID, "addBtn").is_enabled()


def test_add_student(driver):
    driver.get(BASE_URL)

    registration = "TEST-" + uuid.uuid4().hex[:8]

    driver.find_element(By.ID, "name").send_keys("Test Student")
    driver.find_element(By.ID, "registration").send_keys(registration)
    driver.find_element(By.ID, "addBtn").click()

    table = driver.find_element(By.ID, "studentTable")

    assert "Test Student" in table.text
    assert registration in table.text
