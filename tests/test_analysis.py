import pandas as pd
from src.analysis import *

def test_performance_status_thresholds():
    assert performance_status(95)=="On Track"
    assert performance_status(80)=="Moderate Progress"
    assert performance_status(60)=="Needs Attention"
    assert performance_status(40)=="Critical"

def test_activity_metrics():
    df=pd.DataFrame({
        "status":["Completed","Completed","In Progress"],
        "completion_date":["2025-01-02","2025-01-05",None],
        "due_date":["2025-01-03","2025-01-04","2025-01-06"]
    })
    result=activity_metrics(df)
    assert result["total_activities"]==3
    assert result["completed_activities"]==2
    assert result["completion_rate"]==66.67
    assert result["on_time_completion_rate"]==50.0

def test_budget_metrics():
    df=pd.DataFrame({"approved_budget_cfa":[100,300],"actual_expenditure_cfa":[80,270]})
    result=budget_metrics(df)
    assert result["approved_budget_cfa"]==400
    assert result["actual_expenditure_cfa"]==350
    assert result["budget_utilization_rate"]==87.5

def test_achievement_summary():
    results=pd.DataFrame({
        "result_id":["R1","R2"],"indicator_id":["I1","I1"],"target":[100,100],"actual":[80,90]
    })
    indicators=pd.DataFrame({"indicator_id":["I1"],"indicator_name":["Test indicator"],"intervention_area":["Test area"]})
    summary=achievement_summary(results,indicators)
    assert summary.loc[0,"achievement_rate"]==85.0

def test_kpis_and_summaries():
 r=pd.DataFrame({"target":[100,100],"actual":[90,80],"report_month":pd.to_datetime(["2025-01-01","2025-02-01"]),"district_name":["A","A"]})
 a=pd.DataFrame({"status":["Completed","In Progress"],"completion_date":["2025-01-02",None],"due_date":["2025-01-03","2025-01-04"]})
 b=pd.DataFrame({"approved_budget_cfa":[100],"actual_expenditure_cfa":[80],"intervention_area":["X"]})
 k=kpis(r,a,b); assert k["achievement_rate"]==85 and k["in_progress"]==1 and k["budget_utilization_rate"]==80
 assert monthly_trends(r).shape[0]==2 and budget_summary(b,"intervention_area").loc[0,"utilisation_rate"]==80
