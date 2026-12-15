# Research results: consumer lending launch simulation

**10,000 systematic scenarios per strategy · 4 strategies · seed 42 · synthetic EUR assumptions.**

## Decision question
Which illustrative launch policy maximises mean discounted contribution while keeping downside and growth risk inside assumed gates? This is a decision-support exercise, not a forecast of any lender.

## Results

| Policy | Mean loans | Originations | Lifetime loss ratio | Mean discounted contribution | 5th percentile | P(negative contribution) | P(any path breach) | Gate result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cautious pilot | 7,898 | €63.88m | 2.0% | €0.96m | €-1.12m | 24.6% | 50.7% | Fail |
| Balanced launch | 10,334 | €80.76m | 2.3% | €1.60m | €-1.25m | 19.3% | 86.8% | Fail |
| Growth launch | 12,813 | €96.75m | 2.7% | €2.21m | €-1.48m | 17.2% | 98.1% | Fail |
| Repriced balanced | 9,865 | €77.13m | 2.3% | €2.47m | €-0.48m | 8.8% | 82.2% | Fail |

![Risk versus return](01_risk_return.png)

### Interpretation

**No tested policy meets both illustrative probability gates.** Do not select the highest expected contribution as if it were risk-compliant. Recalibrate assumptions, revise the policy or stage a smaller pilot before considering launch.

**Cautious pilot:** Mean disbursements 7,898, mean original lending €63.88m and lifetime losses €1.17m. A 2.0% mean loss ratio means roughly €1.98 of modelled lifetime principal loss per €100 advanced, averaged across paths. Mean discounted contribution is €0.96m; the lowest 5% of outcomes average €-1.64m. Probability of exceeding the lifetime loss limit is 9.1% and the origination cap 42.2%. First-year mean nominal contribution is €-0.67m.

**Balanced launch:** Mean disbursements 10,334, mean original lending €80.76m and lifetime losses €1.74m. A 2.3% mean loss ratio means roughly €2.32 of modelled lifetime principal loss per €100 advanced, averaged across paths. Mean discounted contribution is €1.60m; the lowest 5% of outcomes average €-1.98m. Probability of exceeding the lifetime loss limit is 15.2% and the origination cap 78.2%. First-year mean nominal contribution is €-0.50m.

**Growth launch:** Mean disbursements 12,813, mean original lending €96.75m and lifetime losses €2.41m. A 2.7% mean loss ratio means roughly €2.69 of modelled lifetime principal loss per €100 advanced, averaged across paths. Mean discounted contribution is €2.21m; the lowest 5% of outcomes average €-2.43m. Probability of exceeding the lifetime loss limit is 22.8% and the origination cap 93.7%. First-year mean nominal contribution is €-0.35m.

**Repriced balanced:** Mean disbursements 9,865, mean original lending €77.13m and lifetime losses €1.66m. A 2.3% mean loss ratio means roughly €2.33 of modelled lifetime principal loss per €100 advanced, averaged across paths. Mean discounted contribution is €2.47m; the lowest 5% of outcomes average €-1.20m. Probability of exceeding the lifetime loss limit is 15.4% and the origination cap 72.1%. First-year mean nominal contribution is €-0.20m.

## Distribution and launch economics

![Profit distribution](02_profit_distribution.png)

A positive average is not sufficient: the proportion of negative outcomes and the loss/volume breach frequency matter. The 5th percentile is the lower-tail cutoff, while the mean of the worst 5% measures the depth of adverse outcomes. Probabilities are conditional on synthetic shock distributions, not empirical probabilities.

![Launch timeline](03_launch_timeline.png)

The product originates loans for 12 months and then runs them off until month 47. The timeline includes launch and acquisition costs immediately, interest and servicing over the loan life and modelled credit losses. This is not bank accounting profit or cash liquidity.

![Funnel](04_customer_funnel.png)

Approval = conditional policy approval after an assumed affordability screen. Take-up = disbursed / approved. Higher approvals can grow the loan book but expose it to different risk bands. The repriced policy illustrates the trade-off between margin and customer take-up; demand elasticity is assumed, not measured.

## Deterministic stress tests

| Policy | Scenario | Originations | Loss ratio | Discounted contribution |
| --- | --- | --- | --- | --- |
| Cautious pilot | Reference | €62.35m | 1.7% | €0.91m |
| Cautious pilot | Downside | €44.60m | 4.0% | €-1.05m |
| Cautious pilot | Severe | €36.21m | 6.9% | €-2.40m |
| Balanced launch | Reference | €78.81m | 2.0% | €1.55m |
| Balanced launch | Downside | €56.26m | 4.7% | €-1.17m |
| Balanced launch | Severe | €45.61m | 8.0% | €-3.04m |
| Growth launch | Reference | €94.39m | 2.4% | €2.16m |
| Growth launch | Downside | €67.24m | 5.4% | €-1.38m |
| Growth launch | Severe | €54.42m | 9.1% | €-3.81m |
| Repriced balanced | Reference | €75.24m | 2.0% | €2.41m |
| Repriced balanced | Downside | €53.59m | 4.7% | €-0.47m |
| Repriced balanced | Severe | €43.37m | 8.0% | €-2.39m |

Reference uses all shocks = 0; downside and severe shift credit adversity, weak demand, funding pressure and recovery deterioration jointly. These are imposed stress vectors, not assigned scenario probabilities.

## Risk appetite and launch governance

The illustrative gates are: lifetime principal loss above 3.5% or original lending above €65m in a path; no more than 20% of paths may breach either limit, and no more than 15% may have negative discounted contribution. Limits are synthetic policy choices, not prudential rules.

A practical launch would require market research, country-specific consumer-credit requirements, affordability and underwriting validation, funding and capital planning, complaints and collections readiness, fair customer treatment, operational controls and independent model review. A controlled pilot should track conversion, first-payment default, arrears, vintage losses and customer outcomes before scaling.

## Controlled rollout sensitivity

Hold the repriced balanced policy, fixed launch cost, and economic draws constant; scale applicant volumes to 50%, 65%, 80% or 100% of the original assumption. This is a volume sensitivity, not a hard cap or optimised policy.

| Application scale | Mean originations | Mean discounted contribution | P(negative contribution) | P(any path breach) | Gate result |
| --- | --- | --- | --- | --- | --- |
| 50.0% | €38.57m | €0.79m | 21.4% | 16.6% | Fail |
| 65.0% | €50.14m | €1.29m | 14.7% | 27.0% | Fail |
| 80.0% | €61.70m | €1.80m | 11.4% | 51.3% | Fail |
| 100.0% | €77.13m | €2.47m | 8.8% | 82.2% | Fail |

Lower volume reduces cap pressure but fixed costs consume more margin per loan. Compare both probability gates; if no row passes, further policy redesign or better evidence is needed rather than changing the thresholds to fit the result.

## Important limitations

- Synthetic rates, segment shares, acceptance, cost, PD, LGD and macro correlations; no actual lender data.
- Expected cohort flows conditional on common macro shocks; no individual borrower simulation, arrears/cures, credit-score discrimination, default clustering beyond the common shocks, or individual affordability assessments.
- Fixed hazards and static lifetime macro factors per path; no dynamic macro time series or changes in underwriting over time.
- Instant recovery; no fees, tax, capital costs, liquidity modelling, regulatory APR or IFRS 9 ECL; discounted contribution is not equity NPV or a funding cash-flow forecast.
- No estimation, out-of-time validation or claim of empirical predictive accuracy. The four strategies are deliberately simple and do not exhaust the possible policy space.

## Reproducibility

Run python run_simulation.py --paths 10000 --seed 42. Tables and full path outputs are in this directory. See the project README for model definitions and equations. The script reconciles original principal to scheduled repayments, prepayments and default EAD and reconciles lifetime contribution to income and costs.
