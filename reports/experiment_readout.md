# Zippto Night Owl — Experiment Readout

## 1. Objective

Evaluate whether waiving delivery fees for randomly assigned users increased night-time ordering and whether the additional activity improved contribution economics.

The experiment compares:
- **Treatment:** free_delivery
- **Control:** standard delivery fee

Analysis period: 28 September 2026 onward.

Night is defined as orders placed from 00:00 IST (inclusive) to 04:00 IST (exclusive).

## 2. Experiment Population and Assignment

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night converters | 4,426 | 4,542 |
| Night orders | 13,589 | 15,754 |

There are 42,000 assigned users in total.

All assigned users are retained in user-level metrics, including users with zero night orders. This is an intention-to-treat approach.

### Randomisation balance

City and signup-month distributions were compared between the two groups.

The distributions were broadly similar. This supports comparability on these observed characteristics, but does not prove balance on every possible user characteristic.

No orders from unassigned customers were found in the analysed contribution dataset.

## 3. Primary Experiment Results

| Metric | Control | Free delivery |
|---|---:|---:|
| Night conversion | 21.18% | 21.53% |
| Night orders per assigned user | 0.6501 | 0.7467 |
| Night GMV per assigned user | ₹308.51 | ₹355.09 |
| Night contribution per assigned user | -₹7.26 | -₹26.69 |
| Night AOV | ₹474.54 | ₹475.54 |
| Contribution per night order | -₹11.17 | -₹35.74 |

### Night order frequency

Free delivery increased night orders per assigned user by **14.85%** relative to control.

The user-level bootstrap 95% confidence interval for the treatment-control difference was:

- Difference: +0.0966 night orders per user
- 95% CI: +0.0668 to +0.1264

### Night conversion

The conversion difference was not statistically significant.

- Control: 21.18%
- Free delivery: 21.53%
- Difference: approximately +0.35 percentage points
- Two-proportion z-test p-value: 0.377

The evidence does not establish a conversion improvement.

### Average order value

AOV was nearly unchanged:

- Control: ₹474.54
- Free delivery: ₹475.54

The difference is small. No strong evidence of an AOV improvement was established.

### Contribution economics

The free-delivery group had lower contribution per assigned user.

Treatment-control difference:

- Difference: -₹19.43 per assigned user
- 95% bootstrap CI: -₹20.79 to -₹18.05

The additional ordering activity did not translate into better contribution economics in the observed period.

## 4. Weekly Trend and Possible Novelty Effect

The difference in night-order frequency narrowed over the experiment.

| Week starting | Control orders/user | Free-delivery orders/user |
|---|---:|---:|
| 28 Sep 2026 | 0.0794 | 0.1084 |
| 05 Oct 2026 | 0.0789 | 0.1003 |
| 12 Oct 2026 | 0.0851 | 0.0954 |
| 19 Oct 2026 | 0.0790 | 0.0904 |
| 26 Oct 2026 | 0.0801 | 0.0883 |
| 02 Nov 2026 | 0.0815 | 0.0917 |
| 09 Nov 2026 | 0.0819 | 0.0880 |
| 16 Nov 2026 | 0.0843 | 0.0842 |

Weekly rates are calculated using the full assigned-user count for each group (20,902 control users and 21,098 free-delivery users), including users with zero night orders.

The user-normalised frequency gap narrowed from approximately 0.029 orders per assigned user in the first week to almost zero in the final week.

This pattern is consistent with a fading treatment effect, but it is not sufficient to establish that novelty alone explains the decline.

## 5. Statistical Limitations

- City and signup-month balance checks cover only observed characteristics.
- Conversion was not statistically significant.
- AOV was almost unchanged; a formal treatment-control AOV test is still required before claiming no effect.
- Weekly rates use fixed assigned-user denominators and should not be interpreted as the percentage of users ordering in each week.
- The analysis covers the observed experiment period and does not establish long-term customer retention.

## 6. Conclusion

Free delivery increased night-order frequency and GMV per assigned user, but did not establish a statistically significant conversion improvement.

More importantly, the free-delivery group had substantially worse contribution per assigned user.

The experiment therefore does not support a broad free-delivery rollout on the basis of the observed night-time economics.

A targeted follow-up experiment should test narrower eligibility or time windows and evaluate incremental contribution alongside customer activity.