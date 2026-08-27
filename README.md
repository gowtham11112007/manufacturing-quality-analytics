# Snedecor's F-Test for Manufacturing Batch Quality

This is a Streamlit web application designed for a college capstone project. It serves as a statistical quality-control tool that allows users to upload manufacturing batch measurements, computes descriptive statistics, runs Snedecor's F-test to compare batch variances, visualizes the results, and produces quality-improvement recommendations.

## Setup and Installation

1. Make sure you have Python 3.8+ installed.
2. Navigate to the project directory.
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```

## Project Architecture

The project is structured to enforce a clear separation of concerns:

- `app.py`: The main entry point and home page for the Streamlit application.
- `requirements.txt`: Python package dependencies.
- `data/`: Contains a built-in simulated dataset (`sample_manufacturing_data.csv`).
- `modules/`: Contains the core logic separated by function:
  - `data_processing.py`: Handles file loading, column selection, and data validation/cleaning.
  - `statistics.py`: Calculates descriptive statistics (mean, variance, standard deviation) per batch.
  - `f_test.py`: The core statistical engine that performs Snedecor's F-test.
  - `visualization.py`: Generates Plotly charts (bar charts, box plots, histograms).
  - `quality_analysis.py`: Generates plain-language quality interpretations and recommendations based on the variance data.
- `pages/`: Contains the individual Streamlit pages that make up the multi-page application, handling the UI for data upload, variance analysis, F-testing, pairwise comparison, quality analysis, and report generation.

## Statistical Method: Snedecor's F-Test

### What is it?
Snedecor's F-test is used to compare the variances of two independent samples to determine if they come from populations with equal variances. In manufacturing, comparing variances is crucial because higher variance means a less consistent, potentially out-of-control process.

### Hypotheses
- **Null Hypothesis (H₀):** The true variances of the two batches are equal ($\sigma_1^2 = \sigma_2^2$).
- **Alternative Hypothesis (H₁):** The true variances of the two batches are not equal ($\sigma_1^2 \neq \sigma_2^2$).

### The F-Statistic
To ensure the F-statistic is always $\ge 1$ for a two-tailed test, the tool computes it as:
$$ F = \frac{\text{Larger Sample Variance}}{\text{Smaller Sample Variance}} $$

Where sample variance is calculated with degrees of freedom $N - 1$ (ddof=1).

### p-value and Critical Value
The **p-value** is the probability of observing an F-statistic as extreme as, or more extreme than, the one calculated, assuming the null hypothesis is true. Because this is a two-tailed test, the one-tailed probability is doubled. If the p-value is less than the chosen significance level ($\alpha$), we reject the null hypothesis.

The **Critical F-value** defines the boundary of the rejection region. It is calculated using the F-distribution with degrees of freedom corresponding to the numerator ($N_{num} - 1$) and denominator ($N_{den} - 1$) at $\alpha/2$. If the calculated F-statistic is greater than the Critical F-value, the difference in variance is considered statistically significant.
