# Consumer Lending Strategy — Monte Carlo Simulation

**Author: Steven Amet**

Independent Python research project investigating the launch of an unsecured consumer lending product in a hypothetical new European market. The objective is to compare customer acquisition, credit-risk appetite, pricing and commercial performance under economic uncertainty — not simply maximise lending volume.

**No dashboard, paid API, confidential data or live bank data.** All inputs are illustrative EUR assumptions; this is not a representation of any particular lender or a real launch recommendation.

## Research results

[Read the complete report with charts, interpretations and stress tests](outputs/RESULTS.md) · [Jupyter notebook](Consumer_Lending_Strategy.ipynb)

![Simulated risk and return](outputs/01_risk_return.png)

The main run uses **10,000 shared economic scenarios per strategy**, four policies and a fixed seed of 42. Each dot represents a sampled scenario's expected portfolio outcome, not a borrower. Diamonds are the means of all 10,000 paths for each policy; the chart displays a systematic subsample to keep points readable. A vertical line represents the illustrative 3.5% lifetime credit-loss limit, and the horizontal zero line separates positive and negative discounted contribution. Neither line alone is enough to determine whether a policy meets every risk gate.

## Executive findings (seed 42)

| Strategy | Mean lending | Mean lifetime loss ratio | Mean discounted contribution | Probability of negative contribution | Probability of a loss/volume breach |
|---|---:|---:|---:|---:|---:|
| Cautious pilot | €63.88m | 1.98% | €0.96m | 24.63% | 50.74% |
| Balanced launch | €80.76m | 2.32% | €1.60m | 19.27% | 86.82% |
| Growth launch | €96.75m | 2.69% | €2.21m | 17.22% | 98.14% |
| Repriced balanced | €77.13m | 2.33% | €2.47m | 8.80% | 82.23% |

**No tested strategy meets both illustrative probability gates.** Repricing improves average contribution and reduces the frequency of negative contribution, but the simulated volume cap remains a significant constraint. Lowering applicant volume alone does not resolve both constraints at the tested levels, partly because the fixed launch cost is spread over fewer loans. The appropriate next research step is to redesign the controlled launch, validate pricing and demand assumptions, and revisit operational capacity — not to change the risk limits just to obtain a passing strategy.

## 1. Product and customer assumptions

| Assumption | Illustrative value |
|---|---|
| Product | Fixed-rate, unsecured personal loan, no fees |
| Origination period | 12 monthly cohorts, with gradual ramp-up |
| Loan term | 36 months |
| Full simulation horizon | 47 calendar months (last cohort runs off) |
| Mature monthly applications | 2,500 before scenario and ramp multipliers |
| Fixed launch expense | €900,000, at time zero |
| Variable acquisition expenses | €12/application and €50/disbursed loan |
| Servicing | €4/opening active loan/month |
| Funding | 3% annual starting assumption; scenario dependent |
| Discount rate | 8% annual effective, illustrative |
| Prepayment | 8% annual conditional probability, scenario dependent |

The 12-month ramp factors are 55%, 65%, 75%, 85%, 95%, 100%, 100%, 105%, 110%, 110%, 115%, 115%. Their sum is 11.30, so reference applications are 28,250 before demand shocks. The assumed demand multiplier has mean one in the theoretical normal distribution.

### Customer segmentation

| Segment | Application mix | Affordability pass share | Loan amount | Annual PD | LGD | Reference rate | Reference take-up |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lower risk | 45% | 90% | €8,500 | 1.5% | 60% | 7.9% | 68% |
| Medium risk | 35% | 75% | €6,500 | 4.0% | 65% | 10.9% | 62% |
| Higher risk | 20% | 55% | €4,500 | 9.0% | 70% | 15.9% | 55% |

These rates are nominal annual contractual interest rates, not regulatory APR quotes. Affordability is represented as an assumed segment-level pass share that falls in credit stress. It is not an individual income/expenditure assessment or an actual lending decision model. The same affordability screen is applied to all strategies; the simplified repricing sensitivity does not re-underwrite payment affordability. A real pricing change requires affordability revalidation and customer-outcomes testing.

### Policies tested

| Policy | Approve lower risk | Approve medium risk | Approve higher risk | Pricing |
|---|---:|---:|---:|---|
| Cautious pilot | 80% | 35% | 0% | Reference |
| Balanced launch | 90% | 65% | 15% | Reference |
| Growth launch | 98% | 90% | 55% | Reference |
| Repriced balanced | 90% | 65% | 15% | +1 percentage point on each segment |

Approval percentages are conditional on passing the affordability screen, not percentages of all applicants. Take-up falls by an assumed three percentage points per one percentage point increase in the annual rate; this is a sensitivity assumption, not an estimated elasticity.

## 2. Simulation methodology

### Customer funnel

Applications → affordability-screen pass → policy approval → customer take-up → originations

For each of 12 origination months and three risk segments, the expected number of disbursed loans equals applications × assumed affordability pass share × conditional approval share × take-up. Multiplying by the segment loan size gives original principal. Expected counts can be fractional; the study simulates macro/commercial scenarios, not a finite list of individual borrowers.

### Common economic shocks

The model draws four correlated standard normal factors for credit adversity, weak demand, funding pressure and recovery deterioration. Their correlation matrix is specified in simulation.py; correlations are assumptions, not estimated from market data. The same scenario vectors are used for every strategy, making differences paired rather than comparisons of unrelated random samples. Credit adversity raises PD multiplicatively, reduces affordability pass shares and reduces prepayment; weak demand lowers application volumes and take-up; funding pressure increases funding cost; recovery deterioration raises LGD. Values are bounded to valid ranges. Each scenario's shocks are static over its lifetime. Separate deterministic reference, downside and severe scenarios illustrate imposed economic stresses, not assigned probabilities.

### Amortisation and credit loss

Each loan uses the fixed-payment annuity formula: payment = principal × monthly_rate / (1 − (1 + monthly_rate)^(-36)). Annual PD becomes monthly conditional default probability 1 − (1 − PD)^(1/12); prepayment is transformed similarly. In each month, expected defaults occur first, followed by prepayments of survivors, followed by scheduled instalments for remaining borrowers. EAD (exposure at default) is the contractual opening balance for defaulted loans. The modelled loss is defaulted cohort count × opening balance × LGD; remaining default EAD is recovered immediately. Funding cost is charged on the opening balance for the whole month. This intentionally simplified approach does not model arrears, cures, delayed recoveries or IFRS 9 staging.

### Commercial contribution

Interest received − funding charge − credit losses − servicing − acquisition − launch expense

Discount the monthly contribution at 8% annual effective, with the fixed launch expense at time zero. This measure is a discounted risk-adjusted product contribution, **not** equity NPV, regulatory/accounting earnings, capital-adjusted return or a complete liquidity/cash-flow model. The model separately reconciles original principal to scheduled repayments, prepayments and default EAD, and reconciles nominal contribution to each component. It does not double-count the principal loss.

## 3. What the results mean

- **Lifetime credit-loss ratio:** modelled lifetime principal losses divided by original lending. A mean ratio of 2.33% means an average of €2.33 loss per €100 advanced across paths (mean of individual path ratios, not pooled loss/volume).
- **Mean discounted contribution:** average discounted product economics across scenarios, not a guaranteed profit.
- **5th percentile:** only 5% of simulated outcomes lie below this value. The mean of the worst 5% measures the average depth of downside outcomes.
- **Probability of negative contribution:** share of simulated scenarios with negative discounted contribution, conditional on model assumptions.
- **Volume breach:** original principal across the first 12 months above €65m. The cap is monitored, not enforced in the model; the study tests the risk of exceeding it.
- **Lifetime loss breach:** loss ratio above 3.5%. The union of loss and volume breaches is calculated path by path; do not add their probabilities.
- **Launch gates:** probability of negative contribution ≤15%, and probability of either loss or volume breach ≤20%. These are illustrative decision criteria, not regulatory limits. No policy passes both in the reported run.

![Contribution distribution](outputs/02_profit_distribution.png)

![Launch timeline](outputs/03_launch_timeline.png)

![Customer funnel](outputs/04_customer_funnel.png)

## 4. How this supports product strategy and operations

The research connects product design to acquisition and conversion, pricing, risk segmentation, unit economics and launch governance. A real controlled launch would require market research, country-specific consumer-credit requirements, funding and capital availability, validated affordability and underwriting, operational readiness, collections, customer complaints and fair-treatment monitoring. After launch, a governance pack could compare actual and forecast application volumes, approvals, take-up, arrears, first-payment default, vintage loss rates, complaints and customer outcomes. Separate early-warning and stop/scale thresholds would be agreed before launch.

The analysis intentionally does not suggest that the highest historical or simulated mean is automatically the best decision. Model risk, missing data and assumptions matter as much as the code.

## 5. Reproduce the study

```bash
python -m venv .venv
# Activate the environment for your operating system
pip install -r requirements.txt
python -m pytest -q
python run_simulation.py --paths 10000 --seed 42
jupyter lab
```

The runner writes all charts, the report and CSV tables. It also saves compressed path results for all four strategies. For a fast test, use --paths 1000. Do not overwrite published 10,000-path results with a smaller test run unless intended. The GitHub Actions workflow validates the model, reproduces the full study and executes the notebook before publishing the outputs.

## Project structure

```text
consumer-lending-launch-simulation/
├── README.md
├── Consumer_Lending_Strategy.ipynb
├── simulation.py
├── run_simulation.py
├── requirements.txt
├── tests/test_simulation.py
├── .github/workflows/tests.yml
└── outputs/
    ├── RESULTS.md
    ├── strategy_summary.csv
    ├── stress_scenarios.csv
    ├── rollout_sensitivity.csv
    ├── monthly_cohorts.csv
    ├── segment_funnel.csv
    ├── simulation_paths.csv.gz
    └── 01_risk_return.png ... 04_customer_funnel.png
```

## Limitations and responsible use

Synthetic inputs are not calibrated or empirically validated. This is a scenario model, not an individual credit-decision or IFRS 9 ECL model. No real bank data, confidential interview materials, actual consumer records, official launch criteria or named-lender assumptions are used. Interest-rate sensitivity is simplified, adverse selection from repricing is not modelled, and macro shocks are constant across each lifetime. Taxes, capital, regulatory APR, fees, recoveries timing, currency conversion, fraud and liquidity are excluded. This independent project is intended to demonstrate quantitative research and decision-making; it does not represent or endorse a real bank's policies.
