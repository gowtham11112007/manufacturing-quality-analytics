def generate_quality_summary(stats_df, pairwise_results=None):
    """
    Generates a plain-language summary of the batch qualities based on variance.
    """
    if stats_df.empty or 'Variance' not in stats_df.columns:
        return "Not enough data to generate quality summary."
        
    # Drop NaNs just in case
    valid_stats = stats_df.dropna(subset=['Variance'])
    if valid_stats.empty:
         return "No valid variances calculated."
         
    highest_var_batch = valid_stats.loc[valid_stats['Variance'].idxmax()]
    lowest_var_batch = valid_stats.loc[valid_stats['Variance'].idxmin()]
    
    summary = []
    summary.append(f"**Highest Variance (Least Consistent):** Batch {highest_var_batch['Batch']} with a variance of {highest_var_batch['Variance']:.4f}.")
    summary.append(f"**Lowest Variance (Most Consistent):** Batch {lowest_var_batch['Batch']} with a variance of {lowest_var_batch['Variance']:.4f}.")
    
    if pairwise_results:
        sig_count = sum(1 for res in pairwise_results if res['is_significant'])
        total_pairs = len(pairwise_results)
        summary.append(f"**Significant Differences:** Out of {total_pairs} pairs tested, {sig_count} showed a statistically significant difference in variance.")
        
    interpretation = f"""
    **Interpretation:** 
    Batch {highest_var_batch['Batch']} shows greater process variability compared to the others. This may indicate inconsistency in the manufacturing process for this batch and should be investigated. Conversely, Batch {lowest_var_batch['Batch']} is the most tightly controlled.
    """
    return "\n\n".join(summary) + "\n\n" + interpretation

def get_recommendations():
    """
    Returns a list of generic, hedged improvement recommendations.
    """
    return [
        "**Review Process Conditions:** Consider investigating if temperature, pressure, or operational settings deviated during the production of batches with higher variance.",
        "**Calibration Checks:** Suggest checking the calibration of measurement and production equipment to ensure consistency.",
        "**Raw Material Consistency:** Variability may stem from differences in raw material lots. It might be helpful to track material origins.",
        "**Increased Monitoring:** For batches exhibiting higher variability, recommend increasing the frequency of inline quality checks.",
        "**Standard Operating Procedures (SOPs):** Ensure operators are strictly adhering to SOPs, as human factors can introduce variance."
    ]
