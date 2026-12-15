"""Reusable programme monitoring and evaluation metrics."""
import pandas as pd

def achievement_summary(results: pd.DataFrame, indicators: pd.DataFrame) -> pd.DataFrame:
    merged = results.drop(columns=[c for c in ["indicator_name","intervention_area"] if c in results.columns]).merge(indicators[["indicator_id","indicator_name","intervention_area"]],on="indicator_id",how="left")
    summary = merged.groupby(["intervention_area","indicator_name"],as_index=False).agg(
        total_target=("target","sum"), total_actual=("actual","sum"), reporting_records=("result_id","count"))
    summary["achievement_rate"] = (summary["total_actual"]/summary["total_target"]*100).round(2)
    return summary

def activity_metrics(activities: pd.DataFrame) -> dict:
    total = len(activities)
    completed = int((activities["status"]=="Completed").sum())
    completed_rows = activities[(activities["status"]=="Completed") & activities["completion_date"].notna()].copy()
    if len(completed_rows):
        completed_rows["completion_date"] = pd.to_datetime(completed_rows["completion_date"])
        completed_rows["due_date"] = pd.to_datetime(completed_rows["due_date"])
        on_time = int((completed_rows["completion_date"]<=completed_rows["due_date"]).sum())
    else:
        on_time = 0
    return {
        "total_activities": total,
        "completed_activities": completed,
        "completion_rate": round(completed/total*100,2) if total else 0.0,
        "on_time_completion_rate": round(on_time/len(completed_rows)*100,2) if len(completed_rows) else 0.0
    }

def budget_metrics(budgets: pd.DataFrame) -> dict:
    approved = float(budgets["approved_budget_cfa"].sum())
    spent = float(budgets["actual_expenditure_cfa"].sum())
    return {"approved_budget_cfa":approved,"actual_expenditure_cfa":spent,
            "budget_utilization_rate":round(spent/approved*100,2) if approved else 0.0}

def performance_status(rate: float) -> str:
    if rate >= 90: return "On Track"
    if rate >= 75: return "Moderate Progress"
    if rate >= 50: return "Needs Attention"
    return "Critical"

def kpis(results, activities, budgets):
    am=activity_metrics(activities); bm=budget_metrics(budgets)
    target=float(results["target"].sum()); actual=float(results["actual"].sum())
    completed=activities[activities["status"]=="Completed"]
    return {"target":target,"actual":actual,"achievement_rate":round(actual/target*100,2) if target else 0,
      **am,"on_time_activities":int((pd.to_datetime(completed["completion_date"])<=pd.to_datetime(completed["due_date"])).sum()) if len(completed) else 0,
      "in_progress":int((activities["status"]=="In Progress").sum()),"not_started":int((activities["status"]=="Not Started").sum()),
      "delayed_completed":int((pd.to_datetime(completed["completion_date"])>pd.to_datetime(completed["due_date"])).sum()) if len(completed) else 0,**bm}
def group_summary(df, group, target="target", actual="actual"):
    g=df.groupby(group,as_index=False).agg(target=(target,"sum"),actual=(actual,"sum"))
    g["achievement_rate"]=(g.actual/g.target*100).round(2); return g.sort_values("achievement_rate",ascending=False)
def monthly_trends(results):
    g=results.groupby(results["report_month"].dt.to_period("M").astype(str),as_index=False).agg(target=("target","sum"),actual=("actual","sum"))
    g=g.rename(columns={"report_month":"month"}); g["achievement_rate"]=(g.actual/g.target*100).round(2); return g
def budget_summary(budgets, group):
    g=budgets.groupby(group,as_index=False).agg(approved=("approved_budget_cfa","sum"),spent=("actual_expenditure_cfa","sum"))
    g["utilisation_rate"]=(g.spent/g.approved*100).round(2); return g.sort_values("utilisation_rate",ascending=False)
def data_quality_summary(raw_results, raw_activities, raw_budgets, clean_results):
    return {"raw_results":len(raw_results),"clean_results":len(clean_results),
      "duplicate_result_ids":int(raw_results["result_id"].duplicated().sum()),
      "duplicate_activity_ids":int(raw_activities["activity_id"].duplicated().sum()),
      "missing_actual":int(raw_results["actual"].isna().sum()),
      "negative_actual":int((raw_results["actual"]<0).sum()),
      "nonpositive_target":int((raw_results["target"]<=0).sum()),
      "negative_expenditure":int((raw_budgets["actual_expenditure_cfa"]<0).sum())}
