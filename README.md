# Crop Production Pipeline

This project cleans India's crop production data, stores it in SQLite, and provides an API and dashboard for exploring it.

It uses Python, Pandas, SQLite, FastAPI, and Streamlit.

## Project flow

```text
crop_production.csv → extract → transform and check data → SQLite
                                                           ↓
                                               FastAPI API → dashboard
```

The pipeline records each run's status and data quality counts.

## Requirements

- Python 3.10 or later
- `data/crop_production.csv`

Download the CSV from the [Crop Production in India dataset on Kaggle](https://www.kaggle.com/datasets/abhinand05/crop-production-in-india) and put it here:

```text
data/crop_production.csv
```

The CSV, generated database, and virtual environment are excluded from Git.

## Set up

Open the project folder in VS Code, then open a terminal in that folder. Create and activate a virtual environment and install the packages:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, run this in the terminal and activate the environment again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run the pipeline

With the virtual environment active, run:

```powershell
python main.py
```

The pipeline reads the CSV, cleans the data, saves the clean records to `crops.db`, and refreshes `chart.png`. It prints counts for duplicate rows, missing production, missing area, zero or negative area, and negative production.

Each run replaces the `crop_production` table. The `pipeline_runs` table keeps a history of runs, including status and data quality counts. A run is marked successful after analysis finishes; a failed run includes an error message.

## Start the API

In VS Code, open another terminal in the project folder. Activate the virtual environment and start the API:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn api:app --reload
```

Keep this terminal open while using the API or dashboard.

The interactive API documentation is at <http://127.0.0.1:8000/docs>.

Other endpoints:

- Health check: <http://127.0.0.1:8000/health>
- Summary: <http://127.0.0.1:8000/summary>
- States: <http://127.0.0.1:8000/states>
- Production by crop: <http://127.0.0.1:8000/production?limit=10>
- Karnataka production: <http://127.0.0.1:8000/production?state=Karnataka&limit=10>
- Recent pipeline runs: <http://127.0.0.1:8000/runs?limit=10>

State names are matched without regard to capitalization, so `karnataka` and `Karnataka` both work.

Production totals and yield comparisons exclude coconut because coconut production is counted in nuts while other crops are measured in tonnes. Yield is calculated as total production divided by total area.

## Start the dashboard

Open a third terminal in the project folder, activate the virtual environment, and run:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run dashboard.py
```

Open the address Streamlit prints, usually <http://localhost:8501>.

The dashboard shows crop production and yield, lets you filter by state, and displays recent pipeline runs with their status and quality counts. Keep the API and dashboard terminals open while using the app. Press **Ctrl + C** in a terminal to stop its service.

## Run the tests

From the project folder, with the virtual environment active, run:

```powershell
python -m unittest discover -s tests -v
```

The tests cover CSV extraction, transformation, and data quality counts.

## Project files

- `extract.py` — reads the CSV and checks for required columns
- `transform.py` — cleans the data and calculates yield and production units
- `load.py` — writes clean records to SQLite and saves run details
- `analyse.py` — runs SQL summaries and creates `chart.png`
- `main.py` — runs the pipeline and records whether it succeeded or failed
- `api.py` — provides read-only endpoints for the database
- `dashboard.py` — displays data from the API
- `tests/` — contains the unit tests

## Data and units

Area is measured in hectares. The government dataset catalog describes production in tonnes. This project treats coconut production as a count of nuts, consistent with a [Ministry of Agriculture report](https://sansad.in/getFile/loksabhaquestions/annex/175/AU3327.pdf?source=pqals), and excludes coconut from comparisons with crops measured in tonnes.

Data sources: [Crop Production in India on Kaggle](https://www.kaggle.com/datasets/abhinand05/crop-production-in-india) and the [government dataset catalog](https://www.data.gov.in/catalog/district-wise-season-wise-crop-production-statistics-0).