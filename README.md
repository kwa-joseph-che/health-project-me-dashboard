# Health Project Monitoring & Evaluation Dashboard

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/App-Streamlit-FF4B4B)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-Pytest-brightgreen)](https://pytest.org/)

An end-to-end data analytics portfolio project that simulates monitoring and evaluation of a multi-district public-health programme. It brings indicator achievement, activity implementation and budget utilisation into one interactive dashboard.

> **Synthetic-data notice:** Every record in this repository is artificially generated for learning and demonstration. The datasets do not contain real patient information and do not represent actual facility performance, programme results or financial expenditure.

## Project scenario

A hypothetical public-health programme is implemented across 26 health facilities in six Cameroon-style districts from January 2024 to December 2026. The programme covers five intervention areas:

1. Maternal and child health
2. Malaria prevention and control
3. HIV prevention and awareness
4. Community health worker capacity building
5. Water, sanitation and hygiene (WASH)

## Objectives

- Measure indicator achievement against targets.
- Monitor planned and completed activities, including timeliness.
- Track budget approval, expenditure and utilisation.
- Compare performance across districts, facilities and programme areas.
- Identify performance gaps that may require management attention.
- Provide downloadable CSV extracts for reporting and further analysis.

## Dashboard preview

![Monthly trends](docs/screenshots/trends.png)

![Intervention achievement](docs/screenshots/intervention.png)

![Budget](docs/screenshots/budget.png)

## Key performance indicators

| KPI | Calculation |
|---|---|
| Indicator achievement | Sum of actual results / sum of targets × 100 |
| Activity completion | Completed activities / all planned activities × 100 |
| On-time completion | Completed activities finished by due date / completed activities with dates × 100 |
| Budget utilisation | Actual expenditure / approved budget × 100 |

Illustrative project status thresholds: at least 90% = On Track; 75–89% = Moderate Progress; 50–74% = Needs Attention; below 50% = Critical. These are project-defined demonstration thresholds, not universal standards.

## Repository structure

```text
health-project-me-dashboard/
├── app/
│   └── streamlit_app.py
├── data/
│   ├── raw/                 # Generated source datasets
│   └── processed/           # Cleaned analysis-ready datasets
├── notebooks/
├── src/
│   ├── generate_data.py
│   ├── clean_data.py
│   ├── analysis.py
│   └── database.py
├── sql/
│   └── indicators.sql
├── tests/
│   └── test_analysis.py
├── screenshots/
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Data dictionary

| Dataset | Description |
|---|---|
| `districts.csv` | Six synthetic districts |
| `facilities.csv` | 26 facilities, type, ownership and catchment population |
| `indicators.csv` | Programme indicators, intervention areas and reference targets |
| `indicator_results.csv` | Monthly targets and actual indicator outputs by facility |
| `activities.csv` | Planned activity dates, due dates, completion status and dates |
| `budgets.csv` | Monthly approved budgets and expenditure by facility and programme area |

The generator creates approximately 10,000 monthly indicator-result records, several thousand activity records and 4,680 facility-month-programme-area budget records. Exact counts are printed when the generator runs.

## Data quality and methodology

The generator deliberately introduces a small number of controlled data-quality issues to demonstrate a reproducible cleaning workflow. The cleaning script:
- removes duplicate result, activity and budget identifiers;
- converts negative actual outputs and negative expenditure to missing values;
- excludes indicator records with missing actuals or non-positive targets;
- recalculates achievement and budget-utilisation rates after cleaning;
- exports analysis-ready CSVs to `data/processed/`.

No imputation is applied to missing programme outputs or expenditure because inventing values could misrepresent performance. Excluded records should be investigated in a real programme setting.

## Technology stack

Python, Pandas, NumPy, Plotly, Streamlit, SQLite, SQL and Pytest.

## Run locally (Windows PowerShell)

Open PowerShell in the project folder, then run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python src/generate_data.py
python src/clean_data.py
python src/database.py
pytest -q
streamlit run app/streamlit_app.py
```

If PowerShell blocks environment activation, run this in the same PowerShell window and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Run locally (macOS/Linux)

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python src/generate_data.py
python src/clean_data.py
python src/database.py
pytest -q
streamlit run app/streamlit_app.py
```

## SQLite database

`src/database.py` loads the cleaned tables into `data/processed/programme_monitoring.db`. Example analytical queries are provided in `sql/indicators.sql`.

## Testing

Run:

```bash
pytest -q
```

The tests check performance classification thresholds, activity completion and timeliness calculations, budget utilisation and indicator achievement calculations.

## Verified findings (synthetic data, full period)
- Target 659,585; actual 615,640; achievement **93.3%**.
- Activities: 2,593/3,333 completed (**77.8%**); on-time **35.3%** of completed (generator deliberately allows late completion).
- Budget: CFA 1,943,996,224 approved; CFA 1,637,165,979 spent; utilisation **84.2%**.
- Data quality injected: 12 duplicate result IDs, 8 duplicate activity IDs, 25 missing actuals, 17 negative actuals, 20 non-positive targets, 10 negative expenditures.
- Tests: **5 passed**; Streamlit AppTest 0 exceptions, 7 CSV downloads.

## Deployment
Streamlit Community Cloud: repository `kwa-joseph-che/health-project-me-dashboard`, branch `main`, main file `app/streamlit_app.py`, no secrets required.

## Interpretation and limitations

- All records and values are synthetic and intended only to demonstrate data workflows.
- Targets are illustrative and generated from facility-level reference values.
- The status thresholds are examples and should be adapted to programme agreements and indicator definitions.
- The dashboard does not establish causality or assess intervention impact.
- A real implementation would require approved indicator reference sheets, disaggregation standards, reporting calendars, verification procedures, access controls and documented data governance.

## Potential future improvements

- Add disaggregation by age, sex and vulnerability group where ethically and operationally appropriate.
- Add facility-level early-warning rules and automated monthly reporting.
- Add role-based access, audit trails and offline-first data collection.
- Add data validation rules against a programme indicator reference sheet.
- Deploy the Streamlit application and configure continuous integration.

## Author

**Kwa Joseph Che**  
Medical Laboratory Scientist | Master of Public Health | Health Project Manager | Data Science

GitHub: https://github.com/kwa-joseph-che

## License

MIT License. See `LICENSE`.
