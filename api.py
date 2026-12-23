"""Read-only API for the crop pipeline's SQLite database."""

import os
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query

PROJECT_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("CROP_DB_PATH", str(PROJECT_DIR / "crops.db")))
if not DB_PATH.is_absolute():
    DB_PATH = PROJECT_DIR / DB_PATH

app = FastAPI(
    title="Crop Production API",
    description="Read summaries and crop production results from the ETL database.",
    version="1.0.0",
)


def fetch_all(sql: str, params: tuple = ()) -> list[dict]:
    """Execute a read query and return rows as dictionaries."""
    if not DB_PATH.is_file():
        raise HTTPException(
            status_code=503,
            detail=f"Database not found at {DB_PATH}. Run 'python main.py' first.",
        )

    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params).fetchall()]
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not read the crop database.",
        ) from exc
    finally:
        if conn is not None:
            conn.close()


@app.get("/health")
def health():
    """Confirm that the API process is responding."""
    return {"status": "ok"}


@app.get("/summary")
def summary():
    rows = fetch_all(
        """SELECT COUNT(*) AS records,
                  COUNT(DISTINCT Crop) AS crops,
                  COUNT(DISTINCT State_Name) AS states,
                  ROUND(SUM(CASE WHEN production_unit = 'tonnes'
                                 THEN Production ELSE 0 END), 2)
                      AS production_tonnes
           FROM crop_production"""
    )
    return rows[0]


@app.get("/states")
def states():
    rows = fetch_all(
        "SELECT DISTINCT State_Name AS state FROM crop_production "
        "WHERE State_Name IS NOT NULL ORDER BY state"
    )
    return [row["state"] for row in rows]


@app.get("/production")
def production(
    state: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
):
    """Return production totals and area-weighted yield by crop, in tonnes."""
    where = "WHERE production_unit = 'tonnes'"
    params = []

    if state:
        where += " AND State_Name = ? COLLATE NOCASE"
        params.append(state)

    params.append(limit)

    return fetch_all(
        f"""SELECT Crop AS crop,
                   ROUND(SUM(Production), 2) AS production_tonnes,
                   ROUND(SUM(Area), 2) AS area_hectares,
                   ROUND(SUM(Production) / NULLIF(SUM(Area), 0), 2)
                       AS weighted_yield_tonnes_per_hectare
            FROM crop_production
            {where}
            GROUP BY Crop
            ORDER BY production_tonnes DESC
            LIMIT ?""",
        tuple(params),
    )


@app.get("/runs")
def pipeline_runs(limit: int = Query(default=10, ge=1, le=100)):
    """Return recent pipeline runs."""
    return fetch_all(
        """
        SELECT
            run_id,
            completed_at,
            status,
            records_loaded,
            rows_before,
            duplicate_rows,
            missing_production,
            missing_area,
            non_positive_area,
            negative_production,
            error_message
        FROM pipeline_runs
        ORDER BY run_id DESC
        LIMIT ?
        """,
        (limit,),
    )