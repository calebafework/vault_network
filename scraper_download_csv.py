from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from dotenv import load_dotenv
import pandas as pd
import os
import time
import tempfile
import glob

# Load credentials from .env
load_dotenv()
URL      = os.getenv("QS_URL")
ACCOUNT  = os.getenv("QS_ACCOUNT")
USERNAME = os.getenv("QS_USERNAME")
PASSWORD = os.getenv("QS_PASSWORD")

# Download to script's folder
download_dir = os.path.dirname(os.path.abspath(__file__))

#  Driver Setup 
options = webdriver.ChromeOptions()
# options.add_argument("--headless")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1920,1080")
options.add_experimental_option("prefs", {
    "download.default_directory": download_dir,
    "download.prompt_for_download": False,
})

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


def download_csv():
    # Hover over the visual to reveal the menu button
    visual = wait.until(EC.presence_of_element_located(
        (By.CSS_SELECTOR, "[data-automation-id='visual_controls_floating_container']")
    ))
    ActionChains(driver).move_to_element(visual).perform()
    time.sleep(1)

    # Click the three-dot menu button
    wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, "[data-automation-id='analysis_visual_dropdown_menu_button']")
    )).click()
    time.sleep(1)

    # Click Export to CSV
    wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, "[data-automation-id='dashboard_visual_dropdown_export']")
    )).click()
    print("CSV download started")

    # Wait for file to appear in script folder
    end_time = time.time() + 30
    while time.time() < end_time:
        files = [f for f in glob.glob(os.path.join(download_dir, "*.csv")) if not f.endswith(".crdownload")]
        if files:
            csv_path = max(files, key=os.path.getctime)
            print(f"Downloaded: {csv_path}")
            return csv_path
        time.sleep(1)
    raise TimeoutError("CSV did not download in time")


try:
    login()
    wait_for_dashboard()
    csv_path = download_csv()
    df = pd.read_csv(csv_path)
    print(f"\nTotal rows: {len(df)}")
    print(df.head())
finally:
    driver.quit()