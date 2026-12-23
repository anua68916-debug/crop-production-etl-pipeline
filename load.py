import sqlite3
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

RUN_COLUMNS = {
    "rows_before": "INTEGER NOT NULL DEFAULT 0",
    "duplicate_rows": "INTEGER NOT NULL DEFAULT 0",
    "missing_production": "INTEGER NOT NULL DEFAULT 0",
    "missing_area": "INTEGER NOT NULL DEFAULT 0",
    "non_positive_area": "INTEGER NOT NULL DEFAULT 0",
    "negative_production": "INTEGER NOT NULL DEFAULT 0",
    "status": "TEXT NOT NULL DEFAULT 'success'",
    "error_message": "TEXT",
}


def project_db_path(db):
    db_path = Path(db)
    if not db_path.is_absolute():
        db_path = PROJECT_DIR / db_path
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return db_path


def ensure_run_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pipeline_runs (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT,
            completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            records_loaded INTEGER NOT NULL
        )
    """)

    existing_columns = {
        row[1] for row in conn.execute("PRAGMA table_info(pipeline_runs)")
    }
    for column, sql_type in RUN_COLUMNS.items():
        if column not in existing_columns:
            conn.execute(
                f"ALTER TABLE pipeline_runs ADD COLUMN {column} {sql_type}"
            )


def insert_run(conn, records_loaded, status, quality_report=None, error_message=None):
    report = quality_report or {}
    values = {
        "records_loaded": records_loaded,
        **{
            column: int(report.get(column, 0))
            for column in RUN_COLUMNS
            if column not in {"status", "error_message"}
        },
        "status": status,
        "error_message": error_message,
    }

    columns = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)
    conn.execute(
        f"INSERT INTO pipeline_runs ({columns}) VALUES ({placeholders})",
        tuple(values.values()),
    )


def load(df, db="crops.db"):
    db_path = project_db_path(db)

    with sqlite3.connect(db_path) as conn:
        ensure_run_table(conn)
        df.to_sql("crop_production", conn, if_exists="replace", index=False)

    print("Clean data saved in", db_path, "| table: crop_production | rows:", len(df))


def record_successful_run(records_loaded, quality_report=None, db="crops.db"):
    db_path = project_db_path(db)

    with sqlite3.connect(db_path) as conn:
        ensure_run_table(conn)
        insert_run(
            conn,
            records_loaded=records_loaded,
            status="success",
            quality_report=quality_report,
        )


def record_failed_run(error, db="crops.db"):
    db_path = project_db_path(db)

    with sqlite3.connect(db_path) as conn:
        ensure_run_table(conn)
        insert_run(
            conn,
            records_loaded=0,
            status="failed",
            error_message=str(error)[:1000],
        )


if __name__ == "__main__":
    from extract import extract
    from transform import transform

    quality_report = {}
    clean = transform(extract(), quality_report)
    load(clean)
    record_successful_run(len(clean), quality_report)

    with sqlite3.connect(PROJECT_DIR / "crops.db") as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM crop_production"
        ).fetchone()[0]
        print("Rows found inside database:", count)