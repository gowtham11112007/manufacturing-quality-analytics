"""
Manufacturing Quality Analytics - Vercel Serverless API
Completely self-contained. Zero external module imports.
"""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import scipy.stats
import io
import json
import itertools

app = FastAPI(title="Manufacturing F-Test API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── DATA GENERATION ───────────────────────────────────────────────

def load_sample_data(dataset_name="steel"):
    np.random.seed(42)
    datasets = {
        "steel": {
            "batches": ['Batch A', 'Batch B', 'Batch C', 'Batch D'],
            "means": [450, 452, 448, 455],
            "stds": [5, 5.2, 12.5, 4.8],
            "n": 50
        },
        "pharma": {
            "batches": ['Line 1', 'Line 2', 'Line 3'],
            "means": [200, 200.5, 199.8],
            "stds": [1.2, 1.1, 1.3],
            "n": 100
        },
        "wafer": {
            "batches": ['Machine X', 'Machine Y', 'Machine Z'],
            "means": [150.5, 150.2, 151.0],
            "stds": [0.5, 2.8, 0.6],
            "n": 40
        },
        "battery": {
            "batches": ['Vendor Alpha', 'Vendor Beta', 'Vendor Gamma', 'Vendor Delta', 'Vendor Epsilon'],
            "means": [3.7, 3.71, 3.69, 3.72, 3.7],
            "stds": [0.02, 0.025, 0.08, 0.022, 0.019],
            "n": 80
        },
        "plastic": {
            "batches": ['Shift 1', 'Shift 2'],
            "means": [10.0, 10.1],
            "stds": [0.15, 0.16],
            "n": 200
        }
    }
    if dataset_name not in datasets:
        dataset_name = "steel"
    config = datasets[dataset_name]
    data = []
    for i, batch in enumerate(config["batches"]):
        measurements = np.random.normal(loc=config["means"][i], scale=config["stds"][i], size=config["n"])
        for m in measurements:
            data.append({"Batch": batch, "Measurement": round(float(m), 3)})
    return pd.DataFrame(data)

# ─── VALIDATION ────────────────────────────────────────────────────

def validate_data(df, batch_col, measurement_col):
    if df is None or df.empty:
        return False, "Dataset is empty."
    if batch_col not in df.columns or measurement_col not in df.columns:
        return False, f"Columns '{batch_col}' and/or '{measurement_col}' not found."
    if not pd.api.types.is_numeric_dtype(df[measurement_col]):
        try:
            df[measurement_col] = pd.to_numeric(df[measurement_col])
        except ValueError:
            return False, f"Column '{measurement_col}' must contain numeric values."
    df = df.dropna(subset=[batch_col, measurement_col])
    if df.empty:
        return False, "Dataset is empty after dropping missing values."
    if df[batch_col].nunique() < 2:
        return False, "Need at least two different batches."
    counts = df.groupby(batch_col).size()
    valid_batches = counts[counts >= 2].index
    df = df[df[batch_col].isin(valid_batches)]
    if df[batch_col].nunique() < 2:
        return False, "Not enough valid batches remaining."
    return True, df

# ─── STATISTICS ────────────────────────────────────────────────────

def calculate_descriptive_stats(df, batch_col, measurement_col):
    stats = df.groupby(batch_col)[measurement_col].agg(
        Count='count',
        Mean='mean',
        Variance=lambda x: float(np.var(x, ddof=1)) if len(x) > 1 else 0.0,
        Std_Dev=lambda x: float(np.std(x, ddof=1)) if len(x) > 1 else 0.0,
        Min='min',
        Max='max'
    ).reset_index()
    stats = stats.rename(columns={batch_col: 'Batch'})
    return stats

# ─── F-TEST ────────────────────────────────────────────────────────

def run_f_test(var1, n1, var2, n2, alpha=0.05, name1="Batch 1", name2="Batch 2"):
    if n1 < 2 or n2 < 2:
        return None
    if var1 == 0 and var2 == 0:
        return None
    if var1 >= var2:
        if var2 == 0:
            return None
        f_stat = var1 / var2
        df_num = n1 - 1
        df_den = n2 - 1
    else:
        if var1 == 0:
            return None
        f_stat = var2 / var1
        df_num = n2 - 1
        df_den = n1 - 1
    p_one_tail = 1 - scipy.stats.f.cdf(f_stat, df_num, df_den)
    p_value = min(2 * min(p_one_tail, 1 - p_one_tail), 1.0)
    f_crit = scipy.stats.f.ppf(1 - alpha / 2, df_num, df_den)
    return {
        "f_stat": float(f_stat),
        "p_value": float(p_value),
        "f_crit": float(f_crit),
        "is_significant": bool(p_value < alpha),
        "name1": str(name1),
        "name2": str(name2),
    }

# ─── RECOMMENDATIONS ──────────────────────────────────────────────

def get_recommendations():
    return [
        "Review Process Conditions: Investigate if temperature, pressure, or operational settings deviated during batches with higher variance.",
        "Calibration Checks: Check calibration of measurement and production equipment to ensure consistency.",
        "Raw Material Consistency: Variability may stem from differences in raw material lots. Track material origins.",
        "Increased Monitoring: For batches with higher variability, increase the frequency of inline quality checks.",
        "Standard Operating Procedures: Ensure operators strictly adhere to SOPs, as human factors can introduce variance."
    ]

# ─── API ROUTES ────────────────────────────────────────────────────

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

@app.get("/api/sample")
def get_sample_data(dataset_name: str = "steel"):
    try:
        df = load_sample_data(dataset_name)
        return {
            "columns": df.columns.tolist(),
            "preview": json.loads(df.head(10).to_json(orient="records")),
            "raw_csv": df.to_csv(index=False)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze")
def analyze_data(
    file: UploadFile = File(None),
    raw_csv: str = Form(None),
    batch_col: str = Form(...),
    measurement_col: str = Form(...)
):
    try:
        if file and file.filename:
            contents = file.file.read()
            if file.filename.endswith('.csv'):
                df = pd.read_csv(io.BytesIO(contents))
            elif file.filename.endswith('.xlsx'):
                df = pd.read_excel(io.BytesIO(contents))
            else:
                raise HTTPException(status_code=400, detail="Invalid file format. Use CSV or Excel.")
        elif raw_csv:
            df = pd.read_csv(io.StringIO(raw_csv))
        else:
            raise HTTPException(status_code=400, detail="No data provided.")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading data: {str(e)}")

    is_valid, result = validate_data(df, batch_col, measurement_col)
    if not is_valid:
        raise HTTPException(status_code=400, detail=result)

    clean_df = result
    stats_df = calculate_descriptive_stats(clean_df, batch_col, measurement_col)
    stats_list = json.loads(stats_df.to_json(orient="records"))

    valid_batches = stats_df['Batch'].tolist()
    pairs = list(itertools.combinations(valid_batches, 2))
    pairwise_results = []
    for b1, b2 in pairs:
        s1 = stats_df[stats_df['Batch'] == b1].iloc[0]
        s2 = stats_df[stats_df['Batch'] == b2].iloc[0]
        res = run_f_test(
            float(s1['Variance']), int(s1['Count']),
            float(s2['Variance']), int(s2['Count']),
            alpha=0.05, name1=str(b1), name2=str(b2)
        )
        if res is not None:
            pairwise_results.append(res)

    recs = get_recommendations()
    distribution_data = json.loads(clean_df[[batch_col, measurement_col]].to_json(orient="records"))

    return {
        "stats": stats_list,
        "pairwise": pairwise_results,
        "recommendations": recs,
        "distribution": distribution_data,
        "columns": [batch_col, measurement_col]
    }
