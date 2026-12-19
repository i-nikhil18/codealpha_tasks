# EDA findings

## Questions
1. How did real GDP growth and unemployment evolve?
2. Which quarters show unusually high or low GDP growth?
3. Is GDP growth associated with changes in unemployment?

## Data quality
- 203 quarterly records, 14 original variables; 1959Q1 to 2009Q3.
- Missing cells: 0; exact duplicate rows: 0. No quarter gaps.
- 202 observations available for growth/change analysis; the first quarter is undefined by construction.

## Results
- Average quarterly GDP growth: 0.78%.
- Lowest growth: 1980Q2, -2.05%; highest: 1978Q2, 3.93%.
- 9 quarters flagged by the 1.5 IQR rule (bounds -1.08% to 2.70%); flags are not automatically errors and were retained.
- Pearson r = -0.685; Spearman rho = -0.621.
- HAC regression slope = -0.266 percentage points of unemployment change per 1 percentage point higher GDP growth (95% CI -0.334 to -0.198; p = 1.27e-14).
- At alpha 0.05, reject H0 of zero slope. This is an association, not evidence of causation.

## Implications and limitations
Growth and labor-market indicators can be monitored together; flagged quarters merit historical investigation. The regression is exploratory, uses historical US data ending in 2009, and omits other explanatory variables. HAC with four lags adjusts standard errors for some serial dependence but does not guarantee that all model assumptions hold. It is not a current forecast.
