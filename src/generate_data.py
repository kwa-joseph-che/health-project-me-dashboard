"""Generate reproducible synthetic monitoring and evaluation datasets."""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

def generate():
    rng = np.random.default_rng(SEED)
    RAW.mkdir(parents=True, exist_ok=True)

    districts = pd.DataFrame({
        "district_id": [f"D{i:02d}" for i in range(1, 7)],
        "district_name": ["Bamenda Central", "Bafut", "Tubah", "Santa", "Mbengwi", "Batibo"],
        "region": ["North-West"] * 6
    })

    facility_names = [
        "Bamenda Urban Health Centre","Nkwen Integrated Health Centre","Mankon District Hospital",
        "Mile 4 Health Centre","Bafut District Hospital","Njinteh Health Centre","Bafut Catholic Health Centre",
        "Bambili Health Centre","Tubah District Hospital","Bamessing Health Centre","Santa District Hospital",
        "Akum Health Centre","Mbei Health Centre","Mbengwi District Hospital","Njindom Health Centre",
        "Moghamo Health Centre","Batibo District Hospital","Etchialem Health Centre","Kumbo Road Health Centre",
        "Ntarikon Health Centre","Nkwen Catholic Hospital","Bamenda Regional Hospital","Foncha Street Clinic",
        "Alakuma Health Centre","Mankon Catholic Health Centre","Bamendankwe Health Centre"
    ]
    facilities = pd.DataFrame({
        "facility_id": [f"F{i:03d}" for i in range(1, 27)],
        "facility_name": facility_names,
        "district_id": [f"D{((i-1)//5)+1:02d}" if i <= 25 else "D06" for i in range(1, 27)],
        "facility_type": [("District Hospital" if i in [3,5,9,11,14,17,22] else "Health Centre") for i in range(1,27)],
        "ownership": rng.choice(["Public", "Faith-based", "Private"], 26, p=[0.45,0.45,0.10]),
        "catchment_population": rng.integers(4500, 28000, 26)
    })
    # Ensure all six districts have facilities, with last facility in district 6.
    facilities.loc[25, "district_id"] = "D06"

    indicators = pd.DataFrame([
        ["I01","Maternal and Child Health","Pregnant women receiving at least 4 ANC contacts","Women",1200],
        ["I02","Maternal and Child Health","Deliveries attended by skilled personnel","Deliveries",900],
        ["I03","Maternal and Child Health","Children fully immunised","Children",850],
        ["I04","Malaria Prevention and Control","People reached with malaria prevention messages","People",1800],
        ["I05","Malaria Prevention and Control","Households receiving insecticide-treated nets","Households",700],
        ["I06","HIV Prevention and Awareness","People tested for HIV","People",1000],
        ["I07","HIV Prevention and Awareness","People reached with HIV awareness messages","People",1600],
        ["I08","Community Health Worker Capacity Building","Community health workers trained","CHWs",35],
        ["I09","Community Health Worker Capacity Building","Community visits conducted","Visits",180],
        ["I10","Water, Sanitation and Hygiene","Households reached with hygiene education","Households",900],
        ["I11","Water, Sanitation and Hygiene","Communities conducting sanitation campaigns","Communities",18],
    ], columns=["indicator_id","intervention_area","indicator_name","unit","annual_reference_target_per_facility"])
    indicators["monthly_reference_target_per_facility"] = (indicators["annual_reference_target_per_facility"] / 12).round(1)

    months = pd.date_range("2024-01-01", "2026-12-01", freq="MS")
    seasonality = {1:0.94,2:0.95,3:1.00,4:1.02,5:1.04,6:1.08,7:1.12,8:1.10,9:1.05,10:1.00,11:0.96,12:0.92}
    rows=[]
    for f in facilities.itertuples(index=False):
        facility_factor = rng.uniform(0.68, 1.22)
        for ind in indicators.itertuples(index=False):
            area_factor = rng.uniform(0.88, 1.12)
            for month in months:
                target = max(1, int(ind.monthly_reference_target_per_facility * facility_factor * area_factor))
                trend = 1 + (month.year-2024)*0.025
                achievement_ratio = float(np.clip(rng.normal(0.88 + (month.year-2024)*0.025, 0.13), 0.42, 1.28))
                actual = max(0, int(target * achievement_ratio * seasonality[month.month] * trend))
                rows.append([f"R{len(rows)+1:06d}",f.facility_id,f.district_id,ind.indicator_id,month,target,actual])
    results = pd.DataFrame(rows, columns=["result_id","facility_id","district_id","indicator_id","report_month","target","actual"])
    results["report_month"] = results["report_month"].dt.strftime("%Y-%m-%d")
    results["achievement_rate"] = (results["actual"] / results["target"] * 100).round(2)

    # Activities: approximately 1-2 planned activities per facility/area/month.
    activities=[]
    areas = indicators["intervention_area"].unique().tolist()
    aid=1
    for f in facilities.itertuples(index=False):
        for month in months:
            for area in areas:
                if rng.random() < 0.72:
                    planned = month + pd.Timedelta(days=int(rng.integers(2,20)))
                    duration = int(rng.integers(1,18))
                    due = planned + pd.Timedelta(days=duration)
                    status_roll = rng.random()
                    status = "Completed" if status_roll < 0.78 else ("In Progress" if status_roll < 0.92 else "Not Started")
                    if status == "Completed":
                        completion = due + pd.Timedelta(days=int(rng.integers(-5,12)))
                        completion_date = completion
                    else:
                        completion_date = pd.NaT
                    activities.append([f"A{aid:05d}",f.facility_id,f.district_id,area,
                        f"{area} community outreach activity",planned,due,status,completion_date,
                        int(rng.integers(8,120))])
                    aid += 1
    activities = pd.DataFrame(activities, columns=["activity_id","facility_id","district_id","intervention_area","activity_name","planned_date","due_date","status","completion_date","planned_beneficiaries"])
    for c in ["planned_date","due_date","completion_date"]:
        activities[c] = pd.to_datetime(activities[c]).dt.strftime("%Y-%m-%d")

    # Monthly budget by facility and intervention area.
    budget_rows=[]
    bid=1
    for f in facilities.itertuples(index=False):
        for month in months:
            for area in areas:
                approved = int(rng.integers(180000, 650000))
                utilization = float(np.clip(rng.normal(0.84,0.16),0.35,1.25))
                spent = int(approved*utilization)
                budget_rows.append([f"B{bid:05d}",f.facility_id,f.district_id,area,month,approved,spent])
                bid+=1
    budgets = pd.DataFrame(budget_rows,columns=["budget_id","facility_id","district_id","intervention_area","budget_month","approved_budget_cfa","actual_expenditure_cfa"])
    budgets["budget_month"] = budgets["budget_month"].dt.strftime("%Y-%m-%d")
    budgets["budget_utilization_rate"] = (budgets["actual_expenditure_cfa"]/budgets["approved_budget_cfa"]*100).round(2)

    # Controlled data-quality defects for cleaning demonstration.
    results = pd.concat([results, results.sample(12, random_state=SEED)], ignore_index=True)
    results.loc[results.sample(18, random_state=7).index, "actual"] = -5
    results.loc[results.sample(20, random_state=8).index, "target"] = 0
    results.loc[results.sample(25, random_state=9).index, "actual"] = np.nan
    activities = pd.concat([activities, activities.sample(8, random_state=10)], ignore_index=True)
    budgets.loc[budgets.sample(10, random_state=11).index, "actual_expenditure_cfa"] = -1000

    districts.to_csv(RAW/"districts.csv",index=False)
    facilities.to_csv(RAW/"facilities.csv",index=False)
    indicators.to_csv(RAW/"indicators.csv",index=False)
    results.to_csv(RAW/"indicator_results.csv",index=False)
    activities.to_csv(RAW/"activities.csv",index=False)
    budgets.to_csv(RAW/"budgets.csv",index=False)
    return {"facilities":len(facilities),"districts":len(districts),"indicators":len(indicators),
            "indicator_results":len(results),"activities":len(activities),"budgets":len(budgets)}

if __name__ == "__main__":
    print("Generated synthetic datasets:", generate())
