# Baseline: Invoice Exceptions Today

> **Practice case.** The company is fictional and the data is synthetic. Rates and delays are counted from 5,000 synthetic invoices. Costs use the estimates below.

## By vendor size

| Vendor size | Share of invoices | Exception rate | Exceptions per month | Review cost per year | Share of cost | Average delay (days) |
|---|---|---|---|---|---|---|
| Small | 31% | 23.1% | 353 | $30,976 | 39% | 6.1 |
| Medium | 34% | 16.7% | 284 | $24,921 | 31% | 6.5 |
| Large | 35% | 15.0% | 266 | $23,342 | 29% | 7.1 |
| **All** | **100%** | **18.1%** | **903** | **$79,238** | **100%** | **6.5** |

![Manual review cost per year by vendor size](02-baseline.png)

## Assumptions

| Assumption | Value | Confirm with |
|---|---|---|
| Invoices per year | 60,000 | Given |
| Exceptions someone works | 65% | AP Manager |
| Minutes per exception worked | 15 | AP Manager |
| Loaded hourly cost | $45 | Finance Controller |

- Each vendor size keeps its current share of invoices when scaled to 60,000 a year.
- The same share of exceptions is worked for every vendor size, because Oracle does not record which holds were really chased.
- Average delay is measured from hold to release, in calendar days, for held invoices only. It is not costed in dollars.
- Review cost is staff capacity, not cash, unless it reduces overtime, temporary staff or hiring.

Assumptions are in `config/baseline_cost.toml`. Rerun `python notebooks/02_baseline.py` after changing them.
