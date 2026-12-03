# Customer survey – results (fictional data)

## Summary

- **Recommendation (NPS): 2** (95% CI -4 to 8), based on 742 valid responses.
- **Weakest area:** "Fees are transparent" (mean 2.88, 25.9% agree).
- **Strongest driver of recommendation:** "Fees are transparent" (Spearman ρ = 0.69). Low performance on an important driver makes it the first lever to improve.
- **Digital-first customers rate the app higher** (median 4 vs 3; Mann-Whitney U, p = 0.048, rank-biserial r = 0.09).
- **Preferred channel depends on age** (χ²(9) = 127.5, p < 0.001, Cramér's V = 0.24).

## Data quality

800 responses received; removed 18 speeders (under 120 s), 31 straight-liners and 10 incomplete responses (one response can fall in several groups). 742 kept. Satisfaction scale reliability: Cronbach's α = 0.64.

## Satisfaction items

![Item means](charts/item_means.png)

| item         | statement                         |   mean |   ci_low |   ci_high |   top2_box_pct |
|:-------------|:----------------------------------|-------:|---------:|----------:|---------------:|
| sat_security | I feel my money and data are safe |   3.72 |     3.65 |      3.8  |           61.2 |
| sat_app      | Mobile app is easy to use         |   3.56 |     3.48 |      3.63 |           52.4 |
| sat_branch   | Branch staff are helpful          |   3.49 |     3.41 |      3.57 |           50.5 |
| sat_advice   | Advice fits my needs              |   3.25 |     3.17 |      3.32 |           40.8 |
| sat_fees     | Fees are transparent              |   2.88 |     2.8  |      2.95 |           25.9 |

## Key drivers of recommendation

![Key driver matrix](charts/key_drivers.png)

| item         | statement                         |   spearman_rho | p       |   mean |
|:-------------|:----------------------------------|---------------:|:--------|-------:|
| sat_fees     | Fees are transparent              |           0.69 | < 0.001 |   2.88 |
| sat_advice   | Advice fits my needs              |           0.56 | < 0.001 |   3.25 |
| sat_security | I feel my money and data are safe |           0.46 | < 0.001 |   3.72 |
| sat_app      | Mobile app is easy to use         |           0.41 | < 0.001 |   3.56 |
| sat_branch   | Branch staff are helpful          |           0.34 | < 0.001 |   3.49 |

## NPS by segment

| segment            |   n |   nps |   ci_low |   ci_high |
|:-------------------|----:|------:|---------:|----------:|
| Young professional | 230 |   9.1 |     -1.3 |      20   |
| Retiree            | 145 |   2.1 |    -11   |      15.9 |
| Family             | 234 |  -1.7 |    -12.4 |       9.4 |
| Student            | 133 |  -6   |    -20.3 |       9   |

Overlapping confidence intervals mean differences between segments should not be over-interpreted.

## Main channel by age group (counts)

| age_group   |   App |   Branch |   Online banking |   Phone |
|:------------|------:|---------:|-----------------:|--------:|
| 18-24       |    78 |       21 |               29 |       5 |
| 25-34       |   131 |       25 |               60 |      14 |
| 35-54       |    87 |       43 |               82 |      22 |
| 55+         |    18 |       64 |               38 |      25 |

## Open comments: themes

First-pass keyword coding; in a real study a researcher would read and refine these codes.

| theme               |   comments |   share_of_comments_pct |
|:--------------------|-----------:|------------------------:|
| Fees & transparency |         92 |                    32.9 |
| Mobile app          |         79 |                    28.2 |
| Branch service      |         64 |                    22.9 |
| Advice quality      |         33 |                    11.8 |
| Security & fraud    |         12 |                     4.3 |

## Limitations

- The data is synthetic, so the findings illustrate the method, not real customer opinion.
- Correlation-based driver analysis shows association, not causation.
- Likert items are ordinal; means are reported for readability, and the group comparison uses a rank-based test.
