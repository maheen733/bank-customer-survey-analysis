# Tableau data

These CSV files are prepared for Tableau (or Power BI). Connect to them as text files.

| File | Shape | Use it for |
| --- | --- | --- |
| `survey_long.csv` | one row per respondent × item | item comparisons, filters by segment / age / channel |
| `survey_clean.csv` | one row per respondent | NPS, channel mix, respondent counts |
| `key_drivers.csv` | one row per item | key driver matrix (importance vs performance) |
| `survey_raw.csv` | before cleaning | showing what was removed |

Suggested dashboard:

1. **NPS tile:** calculated field on `survey_clean.csv`:
   `(SUM(IF [nps] >= 9 THEN 1 ELSE 0 END) - SUM(IF [nps] <= 6 THEN 1 ELSE 0 END)) / COUNT([respondent_id]) * 100`
2. **Item bar chart:** `AVG(rating)` by `statement` from `survey_long.csv`, sorted descending.
3. **Key driver scatter:** `mean` (x) vs `spearman_rho` (y) from `key_drivers.csv`, with average reference lines.
4. **Channel by age:** stacked bars of `COUNT(respondent_id)` by `age_group`, coloured by `main_channel`.
5. Filters for `segment` and `main_channel` applied to all sheets.
