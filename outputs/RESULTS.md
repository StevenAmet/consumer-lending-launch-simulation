# Research results: consumer lending launch simulation

**10,000 systematic scenarios per strategy · 4 strategies · seed 42 · synthetic EUR assumptions.**

## Decision question
Which lending approach makes the most money after modelled costs and loan losses, while staying within our assumed risk limits? This is a learning exercise using fictional inputs, not a forecast of any lender.

## Results

Before reading the table: one simulated future (a path) is one set of possible economic conditions, covering the whole launch and repayment period. A loss-making future means the product earns less than its modelled costs and credit losses, after discounting. A credit loss is the unpaid portion of a loan that is not recovered; a product can incur credit losses and still make money overall. Exceeding either risk limit means lending above €65m, lifetime credit losses above 3.5% of original lending, or both. For example, an 8.8% chance of making a loss means 880 out of 10,000 simulated futures — not 880 customers. Contribution is expressed in today's money using an assumed 8% discount rate. See the [plain-English glossary](../README.md#understand-the-results--no-credit-risk-background-needed).

| Policy | Average loans | Money lent | Credit-loss rate | Average contribution (today’s €) | Result near worst 5% | Chance of making a loss | Chance of exceeding either risk limit | Meets both rules? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cautious pilot | 7,898 | €63.88m | 2.0% | €0.96m | €-1.12m | 24.6% | 50.7% | Fail |
| Balanced launch | 10,334 | €80.76m | 2.3% | €1.60m | €-1.25m | 19.3% | 86.8% | Fail |
| Growth launch | 12,813 | €96.75m | 2.7% | €2.21m | €-1.48m | 17.2% | 98.1% | Fail |
| Repriced balanced | 9,865 | €77.13m | 2.3% | €2.47m | €-0.48m | 8.8% | 82.2% | Fail |

![Risk versus return](01_risk_return.png)

### Interpretation

**None of the four lending approaches meets both launch rules.** The most profitable approach on average is not necessarily the safest or most suitable. Test a revised or smaller launch and check the assumptions against real evidence before deciding.

**Cautious pilot:** Average number of loans paid out: 7,898, average money lent €63.88m and unrecovered loan principal over the loans’ full lives €1.17m. A 2.0% average credit-loss rate means about €1.98 of unrecovered loan principal per €100 lent, averaged across simulated futures. Average contribution in today’s money is €0.96m; the worst 5% of simulated results average €-1.64m. The chance of exceeding the 3.5% credit-loss limit is 9.1% and the chance of exceeding the €65m lending limit is 42.2%. Average first-year contribution, before discounting, is €-0.67m.

**Balanced launch:** Average number of loans paid out: 10,334, average money lent €80.76m and unrecovered loan principal over the loans’ full lives €1.74m. A 2.3% average credit-loss rate means about €2.32 of unrecovered loan principal per €100 lent, averaged across simulated futures. Average contribution in today’s money is €1.60m; the worst 5% of simulated results average €-1.98m. The chance of exceeding the 3.5% credit-loss limit is 15.2% and the chance of exceeding the €65m lending limit is 78.2%. Average first-year contribution, before discounting, is €-0.50m.

**Growth launch:** Average number of loans paid out: 12,813, average money lent €96.75m and unrecovered loan principal over the loans’ full lives €2.41m. A 2.7% average credit-loss rate means about €2.69 of unrecovered loan principal per €100 lent, averaged across simulated futures. Average contribution in today’s money is €2.21m; the worst 5% of simulated results average €-2.43m. The chance of exceeding the 3.5% credit-loss limit is 22.8% and the chance of exceeding the €65m lending limit is 93.7%. Average first-year contribution, before discounting, is €-0.35m.

**Repriced balanced:** Average number of loans paid out: 9,865, average money lent €77.13m and unrecovered loan principal over the loans’ full lives €1.66m. A 2.3% average credit-loss rate means about €2.33 of unrecovered loan principal per €100 lent, averaged across simulated futures. Average contribution in today’s money is €2.47m; the worst 5% of simulated results average €-1.20m. The chance of exceeding the 3.5% credit-loss limit is 15.4% and the chance of exceeding the €65m lending limit is 72.1%. Average first-year contribution, before discounting, is €-0.20m.

## Distribution and launch economics

![Profit distribution](02_profit_distribution.png)

A positive average can hide bad outcomes. The chart shows how often the product makes or loses money in the simulated futures. About 5% of outcomes are at or below the 5th-percentile result; averaging those worst outcomes shows how large losses could be in difficult conditions. These percentages describe the model, not measured real-world chances.

![Launch timeline](03_launch_timeline.png)

New loans are paid out during the first 12 months. The model then follows borrowers as they repay their loans, with the final scheduled repayments in month 47. Launch and customer-acquisition costs arise early; interest income, servicing costs and credit losses build up over time. The chart is a simplified product contribution measure, not bank accounting profit or cash available.

![Funnel](04_customer_funnel.png)

Not every applicant receives a loan. First, an assumed affordability check estimates who can manage repayments. Some are then approved under the lending policy, and some approved customers decide to borrow. Take-up is the share of approved customers who actually receive a loan. Higher approvals may increase lending and credit losses; higher interest rates may improve earnings but discourage some customers. The model assumes these effects; it does not estimate them from real data.

## What happens in a difficult economy? (Stress tests)

| Policy | Economic conditions | Money lent | Credit-loss rate | Contribution (today’s €) |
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

Reference means the starting economic assumptions. Downside and Severe mean increasingly difficult conditions: more borrowers default, fewer customers apply, funding becomes more expensive and less money is recovered. These are deliberately chosen examples, not estimates of how likely those conditions are.

## The rules for deciding whether to launch

Rule 1: no more than 15% of simulated futures may lose money overall (negative discounted contribution). Rule 2: no more than 20% may exceed either of two limits: €3.50 of credit losses per €100 originally lent, or €65m of total new lending. A future that exceeds both limits is counted only once. Both rules must be met. These are fictional launch rules, not regulatory requirements.

A practical launch would require market research, country-specific consumer-credit requirements, affordability and underwriting validation, funding and capital planning, complaints and collections readiness, fair customer treatment, operational controls and independent model review. A controlled pilot should track conversion, first-payment default, arrears, vintage losses and customer outcomes before scaling.

## Would a smaller launch work better?

Keep the higher-price balanced strategy, €900,000 launch cost and economic conditions unchanged, but test attracting 50%, 65%, 80% or 100% of the planned applicants. This is a smaller-launch experiment, not an enforced cap or a search of every possible strategy.

| Share of planned applicants | Average money lent | Average contribution (today’s €) | Chance of making a loss | Chance of exceeding either risk limit | Meets both rules? |
| --- | --- | --- | --- | --- | --- |
| 50.0% | €38.57m | €0.79m | 21.4% | 16.6% | Fail |
| 65.0% | €50.14m | €1.29m | 14.7% | 27.0% | Fail |
| 80.0% | €61.70m | €1.80m | 11.4% | 51.3% | Fail |
| 100.0% | €77.13m | €2.47m | 8.8% | 82.2% | Fail |

Lending less makes exceeding the lending limit less likely, but the same upfront launch cost has to be covered by fewer loans. A smaller launch therefore does not automatically solve both problems. Compare both rules, and test a different product design if neither is satisfied.

## Important limitations

- Synthetic rates, segment shares, acceptance, cost, PD, LGD and macro correlations; no actual lender data.
- Expected cohort flows conditional on common macro shocks; no individual borrower simulation, arrears/cures, credit-score discrimination, default clustering beyond the common shocks, or individual affordability assessments.
- Fixed hazards and static lifetime macro factors per path; no dynamic macro time series or changes in underwriting over time.
- Instant recovery; no fees, tax, capital costs, liquidity modelling, regulatory APR or IFRS 9 ECL; discounted contribution is not equity NPV or a funding cash-flow forecast.
- No estimation, out-of-time validation or claim of empirical predictive accuracy. The four strategies are deliberately simple and do not exhaust the possible policy space.

## Reproducibility

Run python run_simulation.py --paths 10000 --seed 42. Tables and full path outputs are in this directory. See the project README for model definitions and equations. The script reconciles original principal to scheduled repayments, prepayments and default EAD and reconciles lifetime contribution to income and costs.
