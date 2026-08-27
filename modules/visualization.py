import plotly.express as px
import plotly.graph_objects as go
from modules.ui_components import plotly_layout

COLOR_SEQ = ['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe']

def plot_variance_bar(stats_df, is_dark):
    fig = px.bar(
        stats_df, 
        x='Batch', 
        y='Variance',
        color='Batch',
        text_auto='.2f',
        color_discrete_sequence=COLOR_SEQ,
    )
    fig.update_layout(**plotly_layout(is_dark))
    fig.update_layout(xaxis_title=None, yaxis_title="Variance (ddof=1)", showlegend=False)
    fig.update_traces(textposition='outside')
    return fig

def plot_boxplots(df, batch_col, measurement_col, is_dark):
    fig = px.box(
        df,
        x=batch_col,
        y=measurement_col,
        color=batch_col,
        points="all", 
        color_discrete_sequence=COLOR_SEQ,
    )
    fig.update_layout(**plotly_layout(is_dark))
    fig.update_layout(xaxis_title=None, yaxis_title="Measurement", showlegend=False)
    return fig

def plot_histogram(df, batch_col, measurement_col, is_dark):
    fig = px.histogram(
        df,
        x=measurement_col,
        color=batch_col,
        barmode='overlay',
        marginal="rug",
        color_discrete_sequence=COLOR_SEQ,
    )
    fig.update_traces(opacity=0.7)
    fig.update_layout(**plotly_layout(is_dark))
    fig.update_layout(xaxis_title="Measurement", yaxis_title="Count", legend_title=None)
    return fig

def plot_pairwise_heatmap(pw_results, is_dark):
    """
    Creates an interactive heatmap for the pairwise F-test results.
    pw_results is a list of dicts with name1, name2, p_value, is_significant.
    """
    import pandas as pd
    import numpy as np
    
    # Extract unique batch names
    batches = sorted(list(set([res['name1'] for res in pw_results] + [res['name2'] for res in pw_results])))
    
    # Initialize a matrix with NaNs
    matrix = pd.DataFrame(np.nan, index=batches, columns=batches)
    
    # Fill the matrix with p-values
    for res in pw_results:
        # F-test is symmetric in terms of significance conclusion, but we can just mirror it for the visual
        matrix.loc[res['name1'], res['name2']] = res['p_value']
        matrix.loc[res['name2'], res['name1']] = res['p_value']
        
    # Diagonal is exactly 1 (a batch compared to itself has identical variance)
    for b in batches:
        matrix.loc[b, b] = 1.0

    # Custom colorscale: Significant (p < alpha) is Red/Warm, Not significant is Blue/Cool
    # We will just use a continuous scale for p-values, where small p-value is distinct
    fig = px.imshow(
        matrix, 
        text_auto=".3f", 
        color_continuous_scale="RdBu" if is_dark else "RdBu_r",
        aspect="auto",
        title="Pairwise P-Value Matrix"
    )
    fig.update_layout(**plotly_layout(is_dark))
    fig.update_layout(
        xaxis_title="Batch", 
        yaxis_title="Batch",
        coloraxis_colorbar=dict(title="P-Value"),
    )
    
    # Remove gridlines for heatmap
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(showgrid=False, zeroline=False)
    return fig
