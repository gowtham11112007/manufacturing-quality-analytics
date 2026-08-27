import scipy.stats

def run_f_test(var1, n1, var2, n2, alpha=0.05, name1="Batch 1", name2="Batch 2"):
    """
    Runs Snedecor's F-test on two sample variances.
    F = larger variance / smaller variance
    """
    if n1 < 2 or n2 < 2:
        return {"error": "Both batches must have at least 2 observations to calculate variance."}
        
    if var1 == 0 and var2 == 0:
        return {"error": "Both batches have zero variance. F-test cannot be performed."}
        
    # Determine numerator and denominator to ensure F >= 1
    if var1 >= var2:
        if var2 == 0:
             return {"error": f"{name2} has zero variance. Cannot divide by zero."}
        f_stat = var1 / var2
        df_num = n1 - 1
        df_den = n2 - 1
        batch_num_name = name1
        batch_den_name = name2
        var_num = var1
        var_den = var2
    else:
        if var1 == 0:
             return {"error": f"{name1} has zero variance. Cannot divide by zero."}
        f_stat = var2 / var1
        df_num = n2 - 1
        df_den = n1 - 1
        batch_num_name = name2
        batch_den_name = name1
        var_num = var2
        var_den = var1
        
    # Calculate two-tailed p-value
    # Since F is always >= 1, the area to the right is 1 - cdf
    p_one_tail = 1 - scipy.stats.f.cdf(f_stat, df_num, df_den)
    p_value = 2 * min(p_one_tail, 1 - p_one_tail)
    
    # Cap p-value at 1.0 just in case
    p_value = min(p_value, 1.0)
    
    # Critical F-value at alpha/2 for a two-tailed test
    f_crit = scipy.stats.f.ppf(1 - alpha/2, df_num, df_den)
    
    is_significant = p_value < alpha
    
    return {
        "f_stat": f_stat,
        "p_value": p_value,
        "f_crit": f_crit,
        "df_num": df_num,
        "df_den": df_den,
        "alpha": alpha,
        "is_significant": is_significant,
        "batch_num_name": batch_num_name,
        "batch_den_name": batch_den_name,
        "var_num": var_num,
        "var_den": var_den,
        "name1": name1,
        "name2": name2,
        "var1": var1,
        "var2": var2
    }
