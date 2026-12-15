"""Clean generated monitoring data and save analysis-ready CSV files."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT/"data"/"raw"
PROCESSED = ROOT/"data"/"processed"

def clean():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    results = pd.read_csv(RAW/"indicator_results.csv", parse_dates=["report_month"])
    results = results.drop_duplicates(subset=["result_id"])
    results["actual"] = pd.to_numeric(results["actual"], errors="coerce")
    results["target"] = pd.to_numeric(results["target"], errors="coerce")
    results.loc[results["actual"] < 0, "actual"] = pd.NA
    results.loc[results["target"] <= 0, "target"] = pd.NA
    results = results.dropna(subset=["actual","target","facility_id","indicator_id"])
    results["achievement_rate"] = (results["actual"]/results["target"]*100).round(2)
    results.to_csv(PROCESSED/"indicator_results_clean.csv",index=False)

    activities = pd.read_csv(RAW/"activities.csv", parse_dates=["planned_date","due_date","completion_date"])
    activities = activities.drop_duplicates(subset=["activity_id"])
    activities["status"] = activities["status"].fillna("Not Reported").str.strip().str.title()
    activities.to_csv(PROCESSED/"activities_clean.csv",index=False)

    budgets = pd.read_csv(RAW/"budgets.csv", parse_dates=["budget_month"])
    budgets = budgets.drop_duplicates(subset=["budget_id"])
    budgets.loc[budgets["actual_expenditure_cfa"] < 0,"actual_expenditure_cfa"] = pd.NA
    budgets = budgets.dropna(subset=["approved_budget_cfa","actual_expenditure_cfa"])
    budgets["budget_utilization_rate"] = (budgets["actual_expenditure_cfa"]/budgets["approved_budget_cfa"]*100).round(2)
    budgets.to_csv(PROCESSED/"budgets_clean.csv",index=False)

    for name in ["districts","facilities","indicators"]:
        pd.read_csv(RAW/f"{name}.csv").to_csv(PROCESSED/f"{name}.csv",index=False)
    return {"indicator_results_clean":len(results),"activities_clean":len(activities),"budgets_clean":len(budgets)}

if __name__ == "__main__":
    print("Cleaning complete:",clean())
