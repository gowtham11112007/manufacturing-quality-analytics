import streamlit as st
import pandas as pd
import sys
import os
import itertools

sys.path.append(os.path.dirname(__file__))

# Import logic modules
from modules.data_processing import load_data, load_sample_data, validate_data
from modules.statistics import calculate_descriptive_stats
from modules.f_test import run_f_test
from modules.quality_analysis import generate_quality_summary, get_recommendations
from modules.visualization import plot_variance_bar, plot_boxplots, plot_histogram, plot_pairwise_heatmap
from modules.ui_components import setup_design_system, metric_card, chart_wrap

# 1. Page Config FIRST
st.set_page_config(
    page_title="Quality Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Setup Design System & Theme
is_dark = setup_design_system()

# 3. Theme Toggle & Header
head_left, head_right = st.columns([10, 1])
with head_left:
    st.markdown("""
    <div style="display: flex; align-items: center; margin-bottom: 2rem;">
        <div style="background-color: var(--accent); width: 36px; height: 36px; border-radius: 8px; display: flex; align-items: center; justify-content: center; margin-right: 12px; color: white; font-weight: bold; font-size: 1.2rem;">F</div>
        <div>
            <h1 style="margin: 0; padding: 0; font-size: 1.5rem; line-height: 1.2; color: var(--text);">Manufacturing Quality Analytics</h1>
            <p style="margin: 0; padding: 0; font-size: 0.85rem; color: var(--text-muted);">Snedecor's F-Test Executive Dashboard</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
with head_right:
    def toggle_theme():
        st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
    theme_label = "☀️ Light" if is_dark else "🌙 Dark"
    st.button(theme_label, on_click=toggle_theme, use_container_width=True)

# 4. State Management
if 'valid_data' not in st.session_state: st.session_state['valid_data'] = None
if 'stats_df' not in st.session_state: st.session_state['stats_df'] = None
if 'full_pairwise_results' not in st.session_state: st.session_state['full_pairwise_results'] = None

# 5. Navigation using Tabs
t_exec, t_upload, t_variance, t_ftest, t_pairs, t_quality, t_export = st.tabs([
    "📊 Exec Summary",
    "1. Data Upload", 
    "2. Variance Analysis", 
    "3. Interactive F-Test", 
    "4. Pairwise Matrix", 
    "5. Quality Analysis", 
    "6. Export"
])


# Helper to auto-process data
def process_dataframe(df, b_col, m_col):
    is_valid, result = validate_data(df, b_col, m_col)
    if is_valid:
        st.session_state['valid_data'] = result
        st.session_state['batch_col'] = b_col
        st.session_state['measurement_col'] = m_col
        
        # Auto-compute stats
        stats = calculate_descriptive_stats(result, b_col, m_col)
        st.session_state['stats_df'] = stats
        
        # Auto-compute pairwise
        valid_batches = stats['Batch'].tolist()
        pairs = list(itertools.combinations(valid_batches, 2))
        full_results = []
        for b1, b2 in pairs:
            s1 = stats[stats['Batch'] == b1].iloc[0]
            s2 = stats[stats['Batch'] == b2].iloc[0]
            res = run_f_test(s1['Variance'], s1['Count'], s2['Variance'], s2['Count'], alpha=0.05, name1=str(b1), name2=str(b2))
            if "error" not in res:
                full_results.append(res)
        st.session_state['full_pairwise_results'] = full_results
        
        return True, "Data processed successfully! Check the Exec Summary."
    return False, result


# ==========================================
# TAB: EXEC SUMMARY (Presentation Mode)
# ==========================================
with t_exec:
    if st.session_state['stats_df'] is None:
        st.markdown("<div style='text-align: center; margin-top: 5rem;'><h2 style='color: var(--text-muted);'>No Data Loaded</h2><p style='color: var(--text-muted);'>Please go to the <b>1. Data Upload</b> tab to load a batch dataset.</p></div>", unsafe_allow_html=True)
    else:
        stats_df = st.session_state['stats_df']
        pw_results = st.session_state.get('full_pairwise_results', [])
        
        st.markdown("### Executive Overview")
        
        # High level KPIs
        k1, k2, k3, k4 = st.columns(4)
        total_batches = len(stats_df)
        total_obs = stats_df['Count'].sum()
        sig_diffs = sum(1 for r in pw_results if r['is_significant'])
        
        with k1: metric_card("Total Batches", str(total_batches))
        with k2: metric_card("Total Observations", str(total_obs))
        with k3: metric_card("Significant Variances", str(sig_diffs), delta="Attention Required" if sig_diffs > 0 else "All Stable", delta_type="warn" if sig_diffs > 0 else "green")
        
        highest_var = stats_df.loc[stats_df['Variance'].idxmax()]
        lowest_var = stats_df.loc[stats_df['Variance'].idxmin()]
        with k4: metric_card("Highest Variance", f"{highest_var['Variance']:.3f}", delta=f"Batch {highest_var['Batch']}", delta_type="neutral")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Side-by-side presentation views
        pc1, pc2 = st.columns([1.5, 1])
        with pc1:
            chart_wrap("Process Stability Overview", "Comparing variance across all active batches", plot_variance_bar(stats_df, is_dark))
            
            # Dynamic Key Points for Presenter
            with st.expander("💡 Presenter Talking Points", expanded=True):
                st.markdown(f"""
                - **Batch {lowest_var['Batch']}** is our most stable production run, serving as the benchmark with a variance of `{lowest_var['Variance']:.3f}`.
                - **Batch {highest_var['Batch']}** requires immediate QA review due to its high variance (`{highest_var['Variance']:.3f}`), which is **{(highest_var['Variance']/lowest_var['Variance']):.1f}x** higher than our best batch.
                - We performed **{len(pw_results)} distinct F-Tests**, uncovering **{sig_diffs} statistically significant** inconsistencies in the production line.
                """)
                
        with pc2:
            summary = generate_quality_summary(stats_df, pw_results)
            st.markdown("<div class='chart-wrap' style='height: 90%;'>", unsafe_allow_html=True)
            st.markdown("#### Quality Assessment")
            st.markdown(summary)
            st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# TAB 1: UPLOAD
# ==========================================
with t_upload:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### Upload Batch Data")
        
        use_sample = st.checkbox("Load Sample Dataset", value=False, help="Instantly populates the dashboard with a simulated dataset.")
        
        df, error_msg = None, None
        if use_sample:
            df, error_msg = load_sample_data()
        else:
            uploaded_file = st.file_uploader("Upload CSV/Excel", type=['csv', 'xlsx'], label_visibility="collapsed")
            if uploaded_file:
                df, error_msg = load_data(uploaded_file)
        
        if error_msg: st.error(error_msg)
            
        if df is not None:
            mc1, mc2 = st.columns(2)
            with mc1: batch_col = st.selectbox("Batch Column", df.columns, index=0)
            with mc2: measurement_col = st.selectbox("Measurement Column", df.columns, index=1 if len(df.columns) > 1 else 0)
            
            # Auto-process instantly
            success, msg = process_dataframe(df, batch_col, measurement_col)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    with col2:
        if df is not None:
            st.markdown("### Raw Data Preview")
            with st.expander("Expand to view raw data records", expanded=True):
                preview_html = '<table class="data-table" style="font-size:0.75rem;"><thead><tr>'
                for col in df.columns[:5]: preview_html += f'<th>{col}</th>'
                preview_html += '</tr></thead><tbody>'
                for _, row in df.head(8).iterrows():
                    preview_html += '<tr>'
                    for col in df.columns[:5]: preview_html += f'<td>{row[col]}</td>'
                    preview_html += '</tr>'
                preview_html += '</tbody></table>'
                st.markdown(preview_html, unsafe_allow_html=True)

# ==========================================
# TAB 2: VARIANCE ANALYSIS
# ==========================================
with t_variance:
    if st.session_state['stats_df'] is not None:
        stats_df = st.session_state['stats_df']
        df = st.session_state['valid_data']
        b_col = st.session_state['batch_col']
        m_col = st.session_state['measurement_col']
        
        st.markdown("### Batch Statistics")
        st.markdown("<p style='color: var(--text-muted);'>A detailed look at the central tendency and dispersion of each production batch.</p>", unsafe_allow_html=True)
        
        # HTML Table for Stats
        table_html = '<table class="data-table"><thead><tr><th>Batch</th><th>N</th><th>Mean</th><th>Variance</th><th>Std Dev</th><th>Min</th><th>Max</th></tr></thead><tbody>'
        for _, row in stats_df.iterrows():
            table_html += f"<tr><td><span class='badge badge-blue'>{row['Batch']}</span></td><td>{row['Count']}</td><td>{row['Mean']:.3f}</td><td>{row['Variance']:.4f}</td><td>{row['Std_Dev']:.4f}</td><td>{row['Min']:.3f}</td><td>{row['Max']:.3f}</td></tr>"
        table_html += '</tbody></table>'
        st.markdown(table_html, unsafe_allow_html=True)
        
        with st.expander("🔍 Key Concept: Why Variance Matters", expanded=False):
            st.info("In manufacturing, **Mean** tells you if you are hitting the target, but **Variance** tells you how consistently you are hitting it. High variance means unpredictable quality, leading to defects and wasted material.")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        c1, c2 = st.columns(2)
        with c1:
            chart_wrap("Data Distribution", "Frequency of measurements per batch", plot_histogram(df, b_col, m_col, is_dark))
        with c2:
            chart_wrap("Box Plots", "Quartiles and outliers", plot_boxplots(df, b_col, m_col, is_dark))
    else:
        st.markdown("<div style='text-align: center; margin-top: 5rem;'><h2 style='color: var(--text-muted);'>No Data Loaded</h2><p style='color: var(--text-muted);'>Please go to the <b>1. Data Upload</b> tab to load a batch dataset.</p></div>", unsafe_allow_html=True)


# ==========================================
# TAB 3: F-TEST (Fully Reactive)
# ==========================================
with t_ftest:
    if st.session_state['stats_df'] is not None:
        stats_df = st.session_state['stats_df']
        valid_batches = stats_df['Batch'].tolist()
        
        st.markdown("### Interactive F-Test Engine")
        st.markdown("<p style='color: var(--text-muted);'>Select any two batches below. The statistical engine computes the results instantly.</p>", unsafe_allow_html=True)
        
        with st.expander("🔍 Key Concept: Snedecor's F-Test", expanded=False):
            st.info("The F-Test calculates a ratio between the variances of two batches. If this ratio (the F-Statistic) is significantly larger than 1, we can mathematically prove the batches were manufactured under different stability conditions.")
            
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: b1 = st.selectbox("Compare Batch:", valid_batches, index=0)
        with c2: b2 = st.selectbox("Against Batch:", valid_batches, index=1 if len(valid_batches)>1 else 0)
        with c3: alpha = st.slider("Significance Level (α)", min_value=0.01, max_value=0.10, value=0.05, step=0.01, help="0.05 is the industry standard. Lower values demand stronger proof of difference.")
        
        if b1 == b2:
            st.warning("Please select two different batches to compare.")
        else:
            s1 = stats_df[stats_df['Batch'] == b1].iloc[0]
            s2 = stats_df[stats_df['Batch'] == b2].iloc[0]
            res = run_f_test(s1['Variance'], s1['Count'], s2['Variance'], s2['Count'], alpha=alpha, name1=str(b1), name2=str(b2))
            
            if "error" in res:
                st.error(res["error"])
            else:
                m1, m2, m3, m4 = st.columns(4)
                with m1: metric_card(f"Var ({b1})", f"{s1['Variance']:.4f}")
                with m2: metric_card(f"Var ({b2})", f"{s2['Variance']:.4f}")
                with m3: metric_card("F-Statistic", f"{res['f_stat']:.4f}")
                with m4: metric_card("P-Value", f"{res['p_value']:.4e}", delta="Significant" if res['is_significant'] else "Not Significant", delta_type="warn" if res['is_significant'] else "green")
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                if res['is_significant']:
                    st.success(f"**Action Required:** The p-value ({res['p_value']:.4f}) is less than {alpha}. We **reject the null hypothesis**. The variance of Batch {res['batch_num_name']} is significantly greater than Batch {res['batch_den_name']}.")
                else:
                    st.info(f"**Stable:** The p-value ({res['p_value']:.4f}) is greater than {alpha}. We **fail to reject the null hypothesis**. The variances are statistically indistinguishable.")
    else:
        st.markdown("<div style='text-align: center; margin-top: 5rem;'><h2 style='color: var(--text-muted);'>No Data Loaded</h2><p style='color: var(--text-muted);'>Please go to the <b>1. Data Upload</b> tab to load a batch dataset.</p></div>", unsafe_allow_html=True)

# ==========================================
# TAB 4: PAIRWISE MATRIX
# ==========================================
with t_pairs:
    if st.session_state['full_pairwise_results']:
        st.markdown("### Batch Comparison Heatmap")
        st.markdown("<p style='color: var(--text-muted);'>Visualizing the p-values across all possible batch combinations.</p>", unsafe_allow_html=True)
        
        with st.expander("🔍 Key Concept: How to read the Matrix", expanded=True):
            st.info("Look for **red (warm) squares**. A red square indicates that the variance between the batch on the X-axis and the Y-axis is statistically significant. Blue (cool) squares indicate stable variance between those batches. The diagonal is always stable (comparing a batch to itself).")
            
        pw_results = st.session_state['full_pairwise_results']
        chart_wrap("Significance Matrix", "Warmer/cooler colors indicate variance differences", plot_pairwise_heatmap(pw_results, is_dark))
        
        with st.expander("View Data Table"):
            html = '<table class="data-table"><thead><tr><th>Comparison</th><th>F-Statistic</th><th>P-Value</th><th>Decision</th></tr></thead><tbody>'
            for res in pw_results:
                badge = "<span class='badge badge-red'>Significant</span>" if res['is_significant'] else "<span class='badge badge-green'>Stable</span>"
                html += f"<tr><td>{res['name1']} vs {res['name2']}</td><td>{res['f_stat']:.4f}</td><td>{res['p_value']:.4e}</td><td>{badge}</td></tr>"
            html += '</tbody></table>'
            st.markdown(html, unsafe_allow_html=True)
    else:
        st.markdown("<div style='text-align: center; margin-top: 5rem;'><h2 style='color: var(--text-muted);'>No Data Loaded</h2><p style='color: var(--text-muted);'>Please go to the <b>1. Data Upload</b> tab to load a batch dataset.</p></div>", unsafe_allow_html=True)

# ==========================================
# TAB 5: QUALITY ANALYSIS
# ==========================================
with t_quality:
    if st.session_state['stats_df'] is not None:
        st.markdown("### Recommendations")
        recs = get_recommendations()
        
        html_recs = "<div style='display: grid; gap: 1rem; margin-top: 1rem;'>"
        for r in recs:
            html_recs += f"<div style='background: var(--card); padding: 1rem 1.5rem; border-radius: var(--radius); border-left: 4px solid var(--accent); box-shadow: var(--shadow);'>{r}</div>"
        html_recs += "</div>"
        
        st.markdown(html_recs, unsafe_allow_html=True)
    else:
        st.markdown("<div style='text-align: center; margin-top: 5rem;'><h2 style='color: var(--text-muted);'>No Data Loaded</h2><p style='color: var(--text-muted);'>Please go to the <b>1. Data Upload</b> tab to load a batch dataset.</p></div>", unsafe_allow_html=True)

# ==========================================
# TAB 6: EXPORT
# ==========================================
with t_export:
    if st.session_state['stats_df'] is not None:
        st.markdown("### Export Engine")
        st.markdown("<p style='color: var(--text-muted);'>Download computed metrics for offline reporting.</p>", unsafe_allow_html=True)
        
        e1, e2 = st.columns(2)
        with e1:
            st.download_button("📥 Download Batch Statistics (CSV)", data=st.session_state['stats_df'].to_csv(index=False).encode('utf-8'), file_name="stats.csv", mime="text/csv", type="primary", use_container_width=True)
        with e2:
            st.download_button("📥 Download Raw Cleaned Data (CSV)", data=st.session_state['valid_data'].to_csv(index=False).encode('utf-8'), file_name="data.csv", mime="text/csv", use_container_width=True)
