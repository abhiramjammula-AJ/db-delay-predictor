# DB Delay Predictor

Predicts whether a Deutsche Bahn train will arrive **6 or more minutes late** at its next stop, using open DB timetable data. Built as a complete service: SQL feature pipeline, gradient-boosted model, FastAPI endpoint, Docker, tests and CI.

> **Status: work in progress (Dec 2026 to Mar 2027).** The pipeline skeleton, feature SQL, baselines and API stub are in place. The model results below will be filled in as the milestones land.

## Why 6 minutes?

Deutsche Bahn counts a train as punctual if it arrives less than 6 minutes late, so this project uses the same threshold.

## Data

The data is the [Deutsche Bahn data](https://huggingface.co/datasets/piebro/deutsche-bahn-data) collected from DB's public Timetables API by [piebro/deutsche-bahn-data](https://github.com/piebro/deutsche-bahn-data). It's licensed CC BY 4.0, Deutsche Bahn. From 2024-07 to 2025-10 it covers the ~100 biggest stations; from 2025-11 onwards it covers all stations.

```bash
python scripts/download_data.py 2024-10 2024-11 2024-12   # monthly Parquet files into data/raw/
```

## How it works

```
monthly Parquet ──► DuckDB: sql/01_stops.sql (clean stops, delays)
                          sql/02_features.sql (previous-stop delay, station history, label)
                ──► baselines + LightGBM (time-based split)
                ──► FastAPI /predict ──► Docker
```

The prediction is made when the train leaves its previous stop. Every feature has to be known at that moment, and `tests/test_features.py` checks this by changing later delays and confirming that the features stay the same.

## Run it

```bash
pip install -r requirements-dev.txt
pytest -q                                   # feature SQL and API tests
PYTHONPATH=src python -m dbdelay.db         # build data/db_delays.duckdb
PYTHONPATH=src python -m dbdelay.baselines 2024-12-01
uvicorn api.main:app --reload               # http://localhost:8000/docs
docker build -t db-delay-predictor . && docker run -p 8000:8000 db-delay-predictor
```

## Results

| Model | PR-AUC | Precision | Recall |
| --- | --- | --- | --- |
| Previous-stop delay baseline | tbd | tbd | tbd |
| Station 28-day average baseline | tbd | tbd | tbd |
| LightGBM | tbd | tbd | tbd |

## Roadmap

- [x] Repo skeleton, feature SQL with leakage test, API stub, Docker, CI
- [ ] Load 3 months, explore delays (by 4 Jan)
- [ ] Baselines scored on a held-out month (by 18 Jan)
- [ ] LightGBM, calibration, error analysis (by 1 Feb)
- [ ] Model served by the API, SHAP reasons (by 15 Feb)
- [ ] Input validation and drift monitoring with [DFAI](https://github.com/abhiramjammula-AJ) (by 1 Mar)
- [ ] Final README, demo, write-up (by 14 Mar)

**Author:** Abhiram Jammula · [GitHub](https://github.com/abhiramjammula-AJ)
