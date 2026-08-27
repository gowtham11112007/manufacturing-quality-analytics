import pandas as pd
import streamlit as st
import os

def load_data(file):
    try:
        if file.name.endswith('.csv'):
            df = pd.read_csv(file)
        elif file.name.endswith('.xlsx'):
            df = pd.read_excel(file)
        else:
            return None, "Unsupported file format. Please upload a CSV or Excel file."
        return df, None
    except Exception as e:
        return None, f"Error loading file: {str(e)}"

def load_sample_data(dataset_name="steel"):
    """
    Generates one of 5 simulated manufacturing datasets for F-Test demonstration.
    """
    import numpy as np
    import pandas as pd
    np.random.seed(42)
    
    datasets = {
        "steel": {
            "name": "Steel Tensile Strength (MPa)",
            "batches": ['Batch A', 'Batch B', 'Batch C', 'Batch D'],
            "means": [450, 452, 448, 455],
            "stds": [5, 5.2, 12.5, 4.8],  # C has high variance
            "n": 50
        },
        "pharma": {
            "name": "Pill Weight (mg)",
            "batches": ['Line 1', 'Line 2', 'Line 3'],
            "means": [200, 200.5, 199.8],
            "stds": [1.2, 1.1, 1.3], # Very stable, low variance
            "n": 100
        },
        "wafer": {
            "name": "Wafer Thickness (nm)",
            "batches": ['Machine X', 'Machine Y', 'Machine Z'],
            "means": [150.5, 150.2, 151.0],
            "stds": [0.5, 2.8, 0.6], # Y is out of control
            "n": 40
        },
        "battery": {
            "name": "Battery Voltage (V)",
            "batches": ['Vendor Alpha', 'Vendor Beta', 'Vendor Gamma', 'Vendor Delta', 'Vendor Epsilon'],
            "means": [3.7, 3.71, 3.69, 3.72, 3.7],
            "stds": [0.02, 0.025, 0.08, 0.022, 0.019], # Gamma is bad
            "n": 80
        },
        "plastic": {
            "name": "Molding Tolerance (mm)",
            "batches": ['Shift 1', 'Shift 2'],
            "means": [10.0, 10.1],
            "stds": [0.15, 0.16], # Almost identical
            "n": 200
        }
    }
    
    if dataset_name not in datasets:
        dataset_name = "steel"
        
    config = datasets[dataset_name]
    
    data = []
    for i, batch in enumerate(config["batches"]):
        # Generate normal distribution
        measurements = np.random.normal(loc=config["means"][i], scale=config["stds"][i], size=config["n"])
        for m in measurements:
            data.append({"Batch": batch, "Measurement": round(m, 3)})
            
    df = pd.DataFrame(data)
    return df, None

def validate_data(df, batch_col, measurement_col):
    if df is None or df.empty:
        return False, "Dataset is empty."
        
    if batch_col not in df.columns or measurement_col not in df.columns:
        return False, f"Columns '{batch_col}' and/or '{measurement_col}' not found in the dataset."
        
    # Check if measurement col is numeric
    if not pd.api.types.is_numeric_dtype(df[measurement_col]):
        # Try to convert
        try:
            df[measurement_col] = pd.to_numeric(df[measurement_col])
        except ValueError:
            return False, f"Column '{measurement_col}' must contain numeric values."
            
    # Handle missing values
    if df[[batch_col, measurement_col]].isnull().values.any():
        st.warning("Warning: Dataset contains missing values in selected columns. They have been dropped.")
        df = df.dropna(subset=[batch_col, measurement_col])
        
    if df.empty:
        return False, "Dataset is empty after dropping missing values."
        
    # Check unique batches
    unique_batches = df[batch_col].nunique()
    if unique_batches < 2:
        return False, "Dataset must contain at least two different batches for variance comparison."
        
    # Check rows per batch
    counts = df.groupby(batch_col).size()
    if (counts < 2).any():
        st.warning(f"Warning: Some batches have fewer than 2 observations and cannot have variance calculated. They will be ignored.")
        valid_batches = counts[counts >= 2].index
        df = df[df[batch_col].isin(valid_batches)]
        
        if df[batch_col].nunique() < 2:
             return False, "Not enough valid batches (with >= 2 observations) remaining to perform F-test."
             
    # Check duplicate rows (just flag)
    if df.duplicated().any():
        st.warning("Notice: Dataset contains duplicate rows. This might be normal for measurement data, but verify if unintended.")

    return True, df
