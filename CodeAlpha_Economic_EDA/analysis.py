"""Task 2: Explore historical US macroeconomic indicators."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
OUT.mkdir(exist_ok=True)
sns.set_theme(style='whitegrid', palette='deep')

# 1. Load and audit the original dataset.
raw = pd.read_csv(ROOT / 'data' / 'macrodata.csv')
audit = pd.DataFrame({'dtype': raw.dtypes.astype(str), 'missing': raw.isna().sum(), 'unique': raw.nunique()})
audit.to_csv(OUT / 'data_audit.csv')
print('Raw shape:', raw.shape, '\n', audit, '\nExact duplicate rows:', raw.duplicated().sum())
df = raw.drop_duplicates().copy()
assert not df.duplicated(['year','quarter']).any(), 'Duplicate quarter detected'
assert not df.isna().any().any(), 'Unexpected missing values'
df['period'] = pd.PeriodIndex.from_fields(year=df.year.astype(int), quarter=df.quarter.astype(int), freq='Q')
df = df.sort_values('period').reset_index(drop=True)
assert list(df.period) == list(pd.period_range(df.period.iloc[0], df.period.iloc[-1], freq='Q')), 'Missing quarter'
df['date'] = df.period.dt.to_timestamp()
# Growth rates and changes avoid comparing two strongly trending levels.
df['gdp_growth_pct'] = df.realgdp.pct_change() * 100
df['unemployment_change_pp'] = df.unemp.diff()
df['consumption_growth_pct'] = df.realcons.pct_change() * 100
features = ['gdp_growth_pct','unemployment_change_pp','consumption_growth_pct','infl','realint']
valid = df.dropna(subset=features).copy()
valid[features].describe().T.to_csv(OUT / 'summary_statistics.csv')
valid[features].corr().to_csv(OUT / 'correlation_matrix.csv')
# 2. Flag unusual GDP growth via the IQR rule; retain legitimate observations.
q1,q3 = valid.gdp_growth_pct.quantile([.25,.75]); iqr=q3-q1
low,high=q1-1.5*iqr,q3+1.5*iqr
anomalies=valid.loc[~valid.gdp_growth_pct.between(low,high), ['period','gdp_growth_pct','unemp']]
anomalies.to_csv(OUT / 'gdp_outliers.csv',index=False)
# 3. Hypothesis: GDP growth is associated with unemployment change.
# H0: population slope = 0; H1: slope != 0. HAC adjusts SEs for serial dependence.
x,y=valid.gdp_growth_pct,valid.unemployment_change_pp
r,_=pearsonr(x,y); rho,_=spearmanr(x,y)
fit=sm.OLS(y,sm.add_constant(x)).fit(cov_type='HAC',cov_kwds={'maxlags':4})
slope=fit.params['gdp_growth_pct']; p=fit.pvalues['gdp_growth_pct']; ci=fit.conf_int().loc['gdp_growth_pct']
# 4. Visual evidence.
fig,axs=plt.subplots(2,1,figsize=(11,7),sharex=True,layout='constrained')
axs[0].plot(valid.date,x); axs[0].axhline(0,color='grey',lw=1); axs[0].set(title='Quarterly real GDP growth',ylabel='Growth (%)')
axs[1].plot(df.date,df.unemp,color='#d97706'); axs[1].set(title='Unemployment rate',ylabel='Rate (%)',xlabel='Year')
fig.savefig(OUT/'economic_trends.png',dpi=160); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5),layout='constrained'); sns.regplot(data=valid,x='gdp_growth_pct',y='unemployment_change_pp',ci=None,scatter_kws={'alpha':.55},ax=ax); ax.set(title='GDP growth and unemployment change',xlabel='Quarterly GDP growth (%)',ylabel='Unemployment change (percentage points)'); fig.savefig(OUT/'growth_vs_unemployment.png',dpi=160); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,6),layout='constrained'); sns.heatmap(valid[features].corr(),annot=True,fmt='.2f',vmin=-1,vmax=1,cmap='vlag',ax=ax); ax.set_title('Correlation of economic indicators'); fig.savefig(OUT/'correlations.png',dpi=160); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4),layout='constrained'); sns.boxplot(data=valid,x='gdp_growth_pct',ax=ax); ax.set(title='GDP growth: distribution and IQR flags',xlabel='Quarterly GDP growth (%)'); fig.savefig(OUT/'growth_distribution.png',dpi=160); plt.close(fig)
# 5. Export cleaned/derived data and a reproducible report.
df.drop(columns='date').to_csv(OUT/'cleaned_macrodata.csv',index=False)
worst=valid.loc[x.idxmin()]; best=valid.loc[x.idxmax()]
report=f'''# EDA findings\n\n## Questions\n1. How did real GDP growth and unemployment evolve?\n2. Which quarters show unusually high or low GDP growth?\n3. Is GDP growth associated with changes in unemployment?\n\n## Data quality\n- {len(raw)} quarterly records, {len(raw.columns)} original variables; {df.period.iloc[0]} to {df.period.iloc[-1]}.\n- Missing cells: {raw.isna().sum().sum()}; exact duplicate rows: {raw.duplicated().sum()}. No quarter gaps.\n- {len(valid)} observations available for growth/change analysis; the first quarter is undefined by construction.\n\n## Results\n- Average quarterly GDP growth: {x.mean():.2f}%.\n- Lowest growth: {worst.period}, {worst.gdp_growth_pct:.2f}%; highest: {best.period}, {best.gdp_growth_pct:.2f}%.\n- {len(anomalies)} quarters flagged by the 1.5 IQR rule (bounds {low:.2f}% to {high:.2f}%); flags are not automatically errors and were retained.\n- Pearson r = {r:.3f}; Spearman rho = {rho:.3f}.\n- HAC regression slope = {slope:.3f} percentage points of unemployment change per 1 percentage point higher GDP growth (95% CI {ci.iloc[0]:.3f} to {ci.iloc[1]:.3f}; p = {p:.3g}).\n- At alpha 0.05, {'reject' if p < .05 else 'do not reject'} H0 of zero slope. This is an association, not evidence of causation.\n\n## Implications and limitations\nGrowth and labor-market indicators can be monitored together; flagged quarters merit historical investigation. The regression is exploratory, uses historical US data ending in 2009, and omits other explanatory variables. HAC with four lags adjusts standard errors for some serial dependence but does not guarantee that all model assumptions hold. It is not a current forecast.\n'''
(OUT/'findings.md').write_text(report,encoding='utf-8'); print(report)
