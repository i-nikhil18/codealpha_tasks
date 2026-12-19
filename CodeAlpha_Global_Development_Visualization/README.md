# CodeAlpha | Data Visualization

## Task 3 — Global Development Dashboard

A visual exploration of income, population and life expectancy across 142 countries between 1952 and 2007. The project uses a static four-panel dashboard and interactive Plotly visualizations to communicate regional trends and historical differences.

### Dataset
1,704 country-year records from the Gapminder example dataset distributed with Plotly Express. Credit: [Gapminder Foundation](https://www.gapminder.org/data/), [Jenny Bryan's Gapminder dataset](https://github.com/jennybc/gapminder), and [Plotly datasets](https://github.com/plotly/datasets). The R dataset excerpt is distributed under CC0; see its source for attribution. Historical data ends in 2007.

### How to run
Tested with Python 3.13.5 and the pinned package versions listed in requirements.

```bash
python -m pip install -r requirements.txt
python dashboard.py
```

Open `outputs/interactive_dashboard.html` in your browser to zoom, hover and toggle series. Open `outputs/animated_development.html` to explore changes over time. Both HTML files contain embedded Plotly JS and work locally without a network connection. GitHub may display HTML as source; download the file to open it in a browser.

### Deliverables
- `dashboard.py`: complete chart-generation source
- `data/gapminder.csv`: original dataset
- `outputs/development_dashboard.png`: static four-panel dashboard
- `outputs/interactive_dashboard.html`: interactive four-panel dashboard
- `outputs/animated_development.html`: animated bubble chart
- `outputs/continent_summary.csv` and `outputs/findings.md`: supporting results

### Main insights
- Unweighted country mean life expectancy rose from 49.1 to 67.0 years.
- Asia shows the largest gain in mean life expectancy among continent groups (24.4 years).
- India's life expectancy rose from 37.4 to 64.7 years.
- Income and longevity are positively associated in the 2007 scatter; the visual does not prove causation.

See [findings](outputs/findings.md) for caveats. A country mean is not a population-weighted global statistic.

![Development dashboard](outputs/development_dashboard.png)

### Tools
Python, pandas, NumPy, Matplotlib and Plotly.
