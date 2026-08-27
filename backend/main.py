from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
import pandas as pd
import io
import itertools
import sys
import os

# Add parent directory to path so we can import from modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.data_processing import validate_data, load_sample_data
from modules.statistics import calculate_descriptive_stats
from modules.f_test import run_f_test
from modules.quality_analysis import get_recommendations

app = FastAPI(title="Manufacturing F-Test API")

# Configure CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

@app.get("/api/sample")
def get_sample_data(dataset_name: str = "steel"):
    df, error = load_sample_data(dataset_name)
    if error:
        raise HTTPException(status_code=500, detail=error)
    
    import json
    # Return columns and first 10 rows for preview
    return {
        "columns": df.columns.tolist(),
        "preview": json.loads(df.head(10).to_json(orient="records")),
        "raw_csv": df.to_csv(index=False) # sending raw csv for simplicity in this demo
    }

@app.post("/api/analyze")
def analyze_data(
    file: UploadFile = File(None),
    raw_csv: str = Form(None), 
    batch_col: str = Form(...),
    measurement_col: str = Form(...)
):
    try:
        if file:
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
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading data: {str(e)}")

    # 1. Validate
    is_valid, result = validate_data(df, batch_col, measurement_col)
    if not is_valid:
        raise HTTPException(status_code=400, detail=result)
    
    clean_df = result
    
    import json
    # 2. Descriptive Stats
    stats_df = calculate_descriptive_stats(clean_df, batch_col, measurement_col)
    stats_list = json.loads(stats_df.to_json(orient="records"))
    
    # 3. Pairwise F-Test
    valid_batches = stats_df['Batch'].tolist()
    pairs = list(itertools.combinations(valid_batches, 2))
    pairwise_results = []
    
    for b1, b2 in pairs:
        s1 = stats_df[stats_df['Batch'] == b1].iloc[0]
        s2 = stats_df[stats_df['Batch'] == b2].iloc[0]
        res = run_f_test(s1['Variance'], s1['Count'], s2['Variance'], s2['Count'], alpha=0.05, name1=str(b1), name2=str(b2))
        if "error" not in res:
            pairwise_results.append(res)
            
    pairwise_safe = []
    if pairwise_results:
        pairwise_safe = json.loads(pd.DataFrame(pairwise_results).to_json(orient="records"))
            
    # 4. Generate recommendations
    recs = get_recommendations()
    
    # 5. Extract distribution data for charts
    distribution_data = json.loads(clean_df[[batch_col, measurement_col]].to_json(orient="records"))
    
    return {
        "stats": stats_list,
        "pairwise": pairwise_safe,
        "recommendations": recs,
        "distribution": distribution_data,
        "columns": [batch_col, measurement_col]
    }
