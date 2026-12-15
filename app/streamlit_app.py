
from pathlib import Path
import sys, pandas as pd, plotly.express as px, streamlit as st
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.analysis import *
st.set_page_config(page_title="Health Project M&E Dashboard",page_icon="📊",layout="wide")
st.title("📊 Health Project Monitoring & Evaluation Dashboard")
st.warning("Synthetic data only — no real patient, facility, programme or expenditure records.")
@st.cache_data
def load():
 p=ROOT/"data"/"processed"; raw=ROOT/"data"/"raw"
 return (pd.read_csv(p/"districts.csv"),pd.read_csv(p/"facilities.csv"),pd.read_csv(p/"indicators.csv"),
 pd.read_csv(p/"indicator_results_clean.csv",parse_dates=["report_month"]),
 pd.read_csv(p/"activities_clean.csv",parse_dates=["planned_date","due_date","completion_date"]),
 pd.read_csv(p/"budgets_clean.csv",parse_dates=["budget_month"]),
 pd.read_csv(raw/"indicator_results.csv"),pd.read_csv(raw/"activities.csv"),pd.read_csv(raw/"budgets.csv"))
districts,facilities,indicators,results,activities,budgets,raw_r,raw_a,raw_b=load()
fac=facilities.merge(districts,on="district_id",how="left")
results=results.merge(indicators[["indicator_id","indicator_name","intervention_area"]],on="indicator_id",how="left").merge(fac[["facility_id","facility_name","district_name"]],on="facility_id",how="left")
activities=activities.merge(fac[["facility_id","facility_name","district_name"]],on="facility_id",how="left")
budgets=budgets.merge(fac[["facility_id","facility_name","district_name"]],on="facility_id",how="left")
with st.sidebar:
 st.header("Filters")
 ds=st.multiselect("District",sorted(fac.district_name.unique()),default=sorted(fac.district_name.unique()))
 areas=st.multiselect("Intervention area",sorted(indicators.intervention_area.unique()),default=sorted(indicators.intervention_area.unique()))
 fs=st.multiselect("Facility",sorted(fac.facility_name.unique()),default=sorted(fac.facility_name.unique()))
 d=st.date_input("Period",(results.report_month.min().date(),results.report_month.max().date()))
start,end=pd.Timestamp(d[0]),(pd.Timestamp(d[1])+pd.offsets.MonthEnd(0)) if len(d)==2 else pd.Timestamp(d[0])
def filt(df,datecol):
 return df[(df[datecol]>=start)&(df[datecol]<=end)&df.district_name.isin(ds)&df.intervention_area.isin(areas)&df.facility_name.isin(fs)]
r,a,b=filt(results,"report_month"),filt(activities,"planned_date"),filt(budgets,"budget_month")
k=kpis(r,a,b)
st.subheader("Executive overview")
cols=st.columns(4)
cols[0].metric("Programme target",f"{k['target']:,.0f}"); cols[1].metric("Actual achievement",f"{k['actual']:,.0f}")
cols[2].metric("Indicator achievement",f"{k['achievement_rate']:.1f}%"); cols[3].metric("Budget utilisation",f"{k['budget_utilization_rate']:.1f}%")
cols=st.columns(4)
cols[0].metric("Activities completed",f"{k['completed_activities']:,}/{k['total_activities']:,}",f"{k['completion_rate']:.1f}%")
cols[1].metric("Completed on time",f"{k['on_time_activities']:,}",f"{k['on_time_completion_rate']:.1f}% of completed")
cols[2].metric("Approved budget",f"CFA {k['approved_budget_cfa']:,.0f}"); cols[3].metric("Actual expenditure",f"CFA {k['actual_expenditure_cfa']:,.0f}")
tabs=st.tabs(["Performance","Activities","Finance","Data quality","Methodology & downloads"])
with tabs[0]:
 m=monthly_trends(r); st.plotly_chart(px.line(m,x="month",y=["target","actual"],markers=True,title="Monthly target vs actual"),width="stretch")
 for title,grp in [("Intervention area","intervention_area"),("District","district_name"),("Facility ranking","facility_name")]:
  g=group_summary(r,grp); st.subheader(title); st.dataframe(g,width="stretch",hide_index=True)
  st.plotly_chart(px.bar(g,x="achievement_rate",y=grp,orientation="h",title=f"Achievement by {title.lower()} (%)"),width="stretch")
 s=achievement_summary(r,indicators); s["status"]=s.achievement_rate.apply(performance_status)
 st.subheader("Indicator rankings"); st.dataframe(s.sort_values("achievement_rate",ascending=False),width="stretch",hide_index=True)
with tabs[1]:
 c=st.columns(4); c[0].metric("Planned",k["total_activities"]);c[1].metric("Completed",k["completed_activities"]);c[2].metric("In progress",k["in_progress"]);c[3].metric("Not started / delayed completed",f"{k['not_started']} / {k['delayed_completed']}")
 st.plotly_chart(px.pie(a.status.value_counts().rename_axis("status").reset_index(name="count"),names="status",values="count",hole=.45,title="Activity status"),width="stretch")
 st.dataframe(a.head(500),width="stretch",hide_index=True)
with tabs[2]:
 for grp in ["intervention_area","district_name"]:
  g=budget_summary(b,grp); st.subheader(f"Budget by {grp}"); st.dataframe(g,width="stretch",hide_index=True)
  st.plotly_chart(px.bar(g,x=grp,y=["approved","spent"],barmode="group"),width="stretch")
with tabs[3]:
 dq=data_quality_summary(raw_r,raw_a,raw_b,results); st.json(dq)
 st.write("Cleaning removes duplicate IDs, invalid negative/non-positive values and missing actuals; no imputation.")
with tabs[4]:
 st.markdown("**Formulas:** achievement = actual/target×100; completion = completed/planned×100; on-time = on-time/completed×100; utilisation = expenditure/approved×100. Thresholds ≥90 On Track, 75–89 Moderate, 50–74 Needs Attention, <50 Critical (illustrative).")
 for label,frame in {"filtered_results":r,"filtered_activities":a,"filtered_budgets":b,"indicator_summary":achievement_summary(r,indicators),"district_summary":group_summary(r,"district_name"),"facility_scorecard":group_summary(r,"facility_name"),"budget_summary":budget_summary(b,"intervention_area")}.items():
  st.download_button(f"Download {label}.csv",frame.to_csv(index=False).encode(),f"{label}.csv","text/csv")
st.caption("Synthetic demonstration by Kwa Joseph Che, MPH — Medical Laboratory Scientist & Health Project Manager.")
