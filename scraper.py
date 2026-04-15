from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from dotenv import load_dotenv
import pandas as pd
import json
import os
import time
import tempfile
# --------------------------
# This is achieving the goal but not entirely, it only grabs the visible rows in the table. It cannot scroll to the rest of the rows.
# --------------------------


# Load credentials from .env
load_dotenv()
URL      = os.getenv("QS_URL")
ACCOUNT  = os.getenv("QS_ACCOUNT")
USERNAME = os.getenv("QS_USERNAME")
PASSWORD = os.getenv("QS_PASSWORD")

#  Driver Setup 
options = webdriver.ChromeOptions()
# options.add_argument("--headless")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1920,1080")

# Use fresh temp profile every run — no cookies
temp_profile = tempfile.mkdtemp()
options.add_argument(f"--user-data-dir={temp_profile}")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 30)


def login():
    driver.get(URL)
    driver.delete_all_cookies()
    time.sleep(2)

    print(f"Step 1 URL: {driver.current_url}")

    #  Username (account name screen is skipped, already in URL) 
    username_field = wait.until(EC.presence_of_element_located((By.ID, "username-input")))
    username_field.clear()
    username_field.send_keys(USERNAME)
    print(f"Username field value: {username_field.get_attribute('value')}")
    driver.find_element(By.ID, "username-submit-button").click()
    time.sleep(2)

    #  Password 
    print(f"Step 2 URL: {driver.current_url}")
    password_field = wait.until(EC.presence_of_element_located((By.ID, "awsui-input-0")))
    password_field.clear()
    password_field.send_keys(PASSWORD)
    driver.find_element(By.ID, "password-submit-button").click()
    time.sleep(3)

    print(f"Final URL: {driver.current_url}")
    print("Logged in")


def wait_for_dashboard():
    wait.until(EC.presence_of_element_located(
        (By.CSS_SELECTOR, "[class*='dashboard'], [class*='sheet'], iframe")
    ))
    time.sleep(3)
    print("Dashboard loaded")


def get_visible_rows():
    rows = {}
    cells = driver.find_elements(By.CSS_SELECTOR, "[data-automation-id^='sn-table-cell-']")
    for cell in cells:
        automation_id = cell.get_attribute("data-automation-id")
        parts = automation_id.split("-")
        
        # Skip non-data cells like sn-table-cell-selection-indicator
        try:
            row_i = int(parts[-2])
            col_i = int(parts[-1])
        except ValueError:
            continue

        text = cell.text.strip()
        if row_i not in rows:
            rows[row_i] = {}
        rows[row_i][col_i] = text
    return rows


def scrape_tables():
    all_data = []
    seen_rows = set()

    visible_rows = get_visible_rows()

    for row_i in sorted(visible_rows.keys()):
        row_dict = visible_rows[row_i]
        row_data = [row_dict.get(col, "") for col in range(5)]
        row_key = tuple(row_data)

        if row_key in seen_rows or all(v == "" for v in row_data):
            continue

        seen_rows.add(row_key)

        #       example output
        # [
        #     {
        #         "date": "2024-07-01",
        #         "code": "AFF009",
        #         "registrations": 35,
        #         "ftds": 6,
        #         "state": "TX"
        #     }
        # ]
        all_data.append({
            "code":          row_data[0],
            "date":          row_data[1],
            "state":         row_data[2],
            "ftds":          int(row_data[3]),
            "registrations": int(row_data[4])
        })

    print(f"\nTotal rows scraped: {len(all_data)}")

    if all_data:
        with open("output.json", "w") as f:
            json.dump(all_data, f, indent=4)
        print("Saved to output.json")
    else:
        print("No data found")

    return all_data


def debug_cell_ids():
    cells = driver.find_elements(By.CSS_SELECTOR, "[data-automation-id^='sn-table-cell-']")
    for cell in cells[:10]:
        print(cell.get_attribute("data-automation-id"))

try:
    login()
    wait_for_dashboard()
    debug_cell_ids()
    scrape_tables()
finally:
    driver.quit()