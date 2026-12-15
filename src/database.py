"""Load cleaned CSV tables into a local SQLite database."""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]

def build_database():
    data=ROOT/"data"/"processed"
    db_path=ROOT/"data"/"processed"/"programme_monitoring.db"
    tables=["districts","facilities","indicators","indicator_results_clean","activities_clean","budgets_clean"]
    with sqlite3.connect(db_path) as conn:
        for table in tables:
            pd.read_csv(data/f"{table}.csv").to_sql(table,conn,if_exists="replace",index=False)
    return db_path

if __name__=="__main__":
    print("SQLite database created:",build_database())
