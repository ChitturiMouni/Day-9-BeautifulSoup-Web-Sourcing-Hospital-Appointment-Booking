# Day 9 — BeautifulSoup Web Sourcing: Hospital Appointment Booking

A Python project that demonstrates extracting **structural HTML tables** from a configured public hospital portal using BeautifulSoup, then saving the results as CSV files with pandas.

## Target public portal

The example target is the official Lal Bahadur Shastri Hospital OPD schedule page:

https://lbsh.delhi.gov.in/lbsh/out-patient-department-opd-schedule

The page publishes OPD schedule tables containing public department, doctor/team, location, days, and timing information. The project extracts semantic HTML tables only. It does not book appointments or retrieve live appointment slots.

## Features

- Parse HTML tables with semantic `<th>` headers or bold first-row `<td>` headers.
- Convert each extracted table into a pandas DataFrame.
- Save extracted tables as CSV files.
- Validate HTTPS URLs against an explicit domain allow-list.
- Handle timeouts, HTTP errors, empty HTML, and pages without structural tables.
- Keep target URL, domain allow-list, timeout, and output directory in `config.json`.
- Use local HTML fixtures and mocked sessions for offline automated tests.
- Run tests on every push and pull request with GitHub Actions.

## Environment setup

Recommended: Python 3.11 or newer.

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the scraper

```bash
python app.py
```

Extracted CSV files are written to the `output/` folder. The console reports HTTP status, number of tables, row counts, and fetch/parse elapsed time.

## Run tests

```bash
python -m pytest
```

Tests use local fixtures and mocked HTTP responses; they do not depend on the live target site.

## Performance measurements

The README includes measured timings from the project packaging environment:
- Import smoke check: recorded below.
- Automated test suite: recorded below.

These are environment-specific timings. Live network fetch time varies with portal response time, network conditions, and server load. The application prints the elapsed time for each real fetch. For repeatable local measurements, run:

```powershell
Measure-Command { python -m pytest }
Measure-Command { python app.py }
```

### Packaging environment measurements

- Dependency import smoke check: **4.188 seconds**.
- Automated test suite: **6.421 seconds**; all tests passed.
- These timings are specific to the packaging environment, not full package installation or live portal fetch time.

## Project structure

```text
Day9_BeautifulSoup_Hospital_Appointment_Booking/
├── app.py
├── scraper.py
├── config.json
├── requirements.txt
├── pytest.ini
├── README.md
├── data/sample_opd_page.html
├── tests/test_scraper.py
├── docs/
│   ├── DESIGN_NOTES.md
│   └── TRADE_OFFS_AND_SECURITY.md
└── .github/workflows/tests.yml
```

## Responsible sourcing and privacy

Use only public, non-authenticated pages and comply with each portal's terms, robots.txt, and rate limits. Do not bypass access controls or collect patient-identifying, appointment-specific, or medical information. Public OPD schedules can change; verify details on the official portal before relying on them.

## Limitations

- The parser handles structural HTML tables, not JavaScript-rendered tables or PDF documents.
- It does not submit forms, make bookings, or retrieve patient-specific availability.
- CSV output is a snapshot and may become outdated.

## GitHub Actions

The workflow in `.github/workflows/tests.yml` installs dependencies and runs `python -m pytest` on every push and pull request.
