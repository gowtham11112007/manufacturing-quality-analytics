import pandas as pd
import numpy as np

def calculate_descriptive_stats(df, batch_col, measurement_col):
    """
    Calculates descriptive statistics per batch.
    Uses ddof=1 for sample variance and sample standard deviation.
    """
    stats = df.groupby(batch_col)[measurement_col].agg(
        Count='count',
        Mean='mean',
        Variance=lambda x: np.var(x, ddof=1) if len(x) > 1 else np.nan,
        Std_Dev=lambda x: np.std(x, ddof=1) if len(x) > 1 else np.nan,
        Min='min',
        Max='max'
    ).reset_index()
    
    # Rename for display
    stats = stats.rename(columns={batch_col: 'Batch'})
    return stats
