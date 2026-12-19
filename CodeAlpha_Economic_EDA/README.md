# CodeAlpha | Exploratory Data Analysis

## Task 2 — US Economic Indicators

An exploratory analysis of historical US quarterly macroeconomic data, with data validation, descriptive statistics, anomaly detection and an exploratory hypothesis test.

### Questions
- How did GDP growth and unemployment change over time?
- Which quarters have unusual GDP growth?
- Is GDP growth associated with unemployment changes?

### Dataset
203 quarterly observations and 14 variables, 1959 Q1–2009 Q3. Source: FRED (Federal Reserve Bank of St. Louis) via [Statsmodels macrodata](https://www.statsmodels.org/dev/datasets/generated/macrodata.html). The packaged dataset is identified as public domain. Data is historical, not current.

### How to run
Tested with Python 3.13.5 and the pinned package versions listed in requirements. From the repository folder:

```bash
python -m pip install -r requirements.txt
python analysis.py
```

No internet is needed to analyze the included CSV after dependencies are installed.

### Deliverables
- `analysis.py`: complete analysis and chart generation
- `data/macrodata.csv`: source data
- `outputs/`: audit, summary statistics, correlations, cleaned data, anomaly flags, plots and findings report

### Main results
- No missing values or duplicate rows in the original data.
- Nine GDP-growth outlier flags using the 1.5 IQR rule.
- Pearson correlation between GDP growth and unemployment change: -0.685.
- Exploratory regression with HAC standard errors: slope -0.266, p = 1.27e-14. Association does not imply causation.

See [the findings report](outputs/findings.md) for details and limitations.

![Economic trends](outputs/economic_trends.png)

![Growth vs unemployment](outputs/growth_vs_unemployment.png)

### Tools
Python, pandas, Matplotlib, Seaborn, SciPy and Statsmodels.
