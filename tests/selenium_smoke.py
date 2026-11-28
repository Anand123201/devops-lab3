# Run after docker compose is up. Install selenium and a compatible Chrome/Chromium driver.
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

driver = webdriver.Chrome()
try:
    driver.get("http://localhost:5000")
    WebDriverWait(driver, 10).until(lambda d: "Lab 3" in d.title or "Welcome" in d.page_source)
    assert "Welcome" in driver.page_source
    print("PASS: Home page rendered")
finally:
    driver.quit()
