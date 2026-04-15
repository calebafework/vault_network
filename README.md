NO access to API so scraping was necessary, I have had experience with selenium and ocr but thought selenium would be more reliable.

**Installation**

- **Prerequisites:** Python 3.10+ and Google Chrome installed.
- Create and activate a virtual environment (Windows):

	- `python -m venv .venv`
	- `.venv\Scripts\activate`

- Install dependencies:

	- `pip install --upgrade pip`
	- `pip install -r requirements.txt`

- ChromeDriver: ensure a matching ChromeDriver is available on `PATH` or let `webdriver-manager` manage it. If you prefer manual install, download the driver matching your Chrome version and put it on `PATH`.

**.env setup**

1. Copy the example file to `.env`:

	 - `copy .env.example .env` (Windows cmd)

2. Edit `.env` and set your values for the following variables:

	 - `QS_URL` — the URL to open (dashboard/login link)
	 - `QS_ACCOUNT` — account identifier (if used)
	 - `QS_USERNAME` — your username
	 - `QS_PASSWORD` — your password

An example `.env.example` file is included in the repository.

**Run the scripts**

- To run the basic scraper that writes `output.json`:

	- `python scraper.py`

- To run the CSV downloader script:

	- `python scraper_download_csv.py`

**Notes & Troubleshooting**

- If Selenium raises a `SessionNotCreatedException` or ChromeDriver errors, verify your Chrome version and install the matching ChromeDriver, or configure `webdriver-manager` to handle the driver automatically.
- If downloads do not appear, check browser download settings and permissions; the CSV downloader expects the file to appear in the script folder.

If you want, I can also add a short script to automatically download and use the correct ChromeDriver via `webdriver-manager`.
