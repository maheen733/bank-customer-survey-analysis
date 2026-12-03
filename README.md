# Bank customer survey analysis

A complete quantitative and qualitative analysis of a **customer satisfaction survey** for a retail bank, from raw responses to findings a business unit can act on: data cleaning, descriptive statistics with confidence intervals, Net Promoter Score, significance tests, a key driver analysis and coding of open comments. The cleaned data is exported in a shape that is ready for a Tableau dashboard.

The survey data is **synthetic** (800 invented respondents) so the full workflow can be shared publicly. Effects are built in on purpose, so the analysis has realistic patterns to discover.

![Key driver matrix](output/charts/key_drivers.png)

## Results at a glance

Full report: [`output/report.md`](output/report.md)

- **NPS 2** (95% bootstrap CI −4 to 8) from 742 valid responses.
- **Fee transparency is both the weakest area and the strongest driver of recommendation** (mean 2.88 of 5; Spearman ρ = 0.69), so it is the first lever to improve.
- **Preferred channel depends on age** (χ²(9) = 127.5, p < 0.001, Cramér's V = 0.24).
- **Digital-first customers rate the app slightly higher** (Mann-Whitney U, p = 0.048, small effect r = 0.09). Statistically significant but small: an example of why effect sizes matter.
- NPS differences between segments are within overlapping confidence intervals and are not over-interpreted.

These numbers describe the invented data only.

## Method

| Step | What is done | Why |
| --- | --- | --- |
| Data cleaning | Remove speeders (< 2 min), straight-liners (same answer on every item) and incomplete responses | Low-quality panel answers distort results |
| Reliability | Cronbach's α for the 5-item satisfaction scale (0.64) | Checks that items measure a common construct |
| Descriptives | Means with 95% confidence intervals, top-2-box % | Shows both level and uncertainty |
| NPS | % promoters (9–10) − % detractors (0–6), bootstrap CI, by segment | Standard recommendation metric in banking |
| Group differences | χ² test with Cramér's V; Mann-Whitney U with rank-biserial r | Tests suited to categorical and ordinal (Likert) data, with effect sizes |
| Key drivers | Spearman correlation of each item with NPS, plotted against item performance | Identifies what to fix first |
| Open comments | Keyword-based first-pass theme coding | Links quantitative scores to customers' own words |

Limitations: correlation is not causation, and Likert means are reported for readability even though the data is ordinal.

## Run it

Python 3.10+.

```bash
pip install -r requirements.txt
python -m survey          # writes output/report.md, output/charts/*.png and tableau/*.csv
pytest -q                 # 11 tests
```

## Tableau

The [`tableau/`](tableau) folder holds analysis-ready CSV files (including a tidy long-format table) and a suggested dashboard layout.

## Project structure

```
survey/generate.py   synthetic survey with built-in effects and low-quality responses
survey/analysis.py   cleaning, statistics, NPS, tests, key drivers, comment coding
survey/report.py     charts, Markdown report and Tableau exports
tests/               pytest suite (formulas, cleaning, known effects, outputs)
```

## License

MIT
