"""Run the study, save charts, tables and a Markdown report. No external data."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from simulation import *

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs'
COLORS=['#4178a8','#17877c','#cf8039','#80569e']

def millions(x):return f'€{x/1e6:,.2f}m'
def pct(x):return f'{100*x:.1f}%'
def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,row))+' |' for row in rows])

def main(n=10000,seed=42):
    OUT.mkdir(exist_ok=True)
    z=shocks(n,seed)
    paths=[];months=[];segments=[];stats=[];scenarios=[]
    for policy in POLICIES:
        p,m,s=simulate(policy,z)
        p.insert(1,'path',np.arange(n));paths.append(p);months.append(m);segments.append(s);stats.append(summarise(p))
        for name,shock in [('Reference',[0,0,0,0]),('Downside',[1.5,1.25,1.,1.5]),('Severe',[2.5,2.,2.,2.5])]:
            v,_,_=simulate(policy,np.array([shock]));scenarios.append({'scenario':name,**v.iloc[0].to_dict()})
    p=pd.concat(paths,ignore_index=True); m=pd.concat(months,ignore_index=True); s=pd.concat(segments,ignore_index=True); summary=pd.DataFrame(stats); stress=pd.DataFrame(scenarios)
    scale_rows=[]
    for scale in [.50,.65,.80,1.]:
        sp,_,_=simulate(POLICIES[-1],z,application_scale=scale)
        scale_rows.append({'application_scale':scale,**summarise(sp)})
    scaling=pd.DataFrame(scale_rows)
    scaling.to_csv(OUT/'rollout_sensitivity.csv',index=False)
    summary.to_csv(OUT/'strategy_summary.csv',index=False);stress.to_csv(OUT/'stress_scenarios.csv',index=False);m.to_csv(OUT/'monthly_cohorts.csv',index=False);s.to_csv(OUT/'segment_funnel.csv',index=False)
    p[['policy','path','applications','loans','originations','lifetime_credit_loss','lifetime_loss_ratio','discounted_contribution','year1_contribution','peak_opening_ead']].to_csv(OUT/'simulation_paths.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    assert p.principal_reconciliation.abs().max()<1e-5 and p.profit_reconciliation.abs().max()<1e-5
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
    fig,ax=plt.subplots(figsize=(9,5.6));
    for i,pol in enumerate(POLICIES):
        q=p[p.policy==pol.name]; sample=q.iloc[::max(1,n//2200)]
        ax.scatter(sample.lifetime_loss_ratio*100,sample.discounted_contribution/1e6,s=7,alpha=.16,color=COLORS[i],rasterized=True)
        ax.scatter(q.lifetime_loss_ratio.mean()*100,q.discounted_contribution.mean()/1e6,s=95,marker='D',edgecolor='white',linewidth=1.2,color=COLORS[i],label=pol.name)
    ax.axvline(GATES['loss_ratio']*100,color='#7b8791',ls='--',lw=1,label='Illustrative lifetime loss limit');ax.axhline(0,color='#7b8791',lw=1)
    ax.set(xlabel='Lifetime credit losses / original principal (%)',ylabel='Discounted contribution (€m)',title='Growth, credit losses and profitability across simulated launch outcomes');ax.legend(fontsize=8,loc='best');ax.grid(alpha=.15);fig.tight_layout();fig.savefig(OUT/'01_risk_return.png');plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5.4));
    for i,pol in enumerate(POLICIES):
        q=p[p.policy==pol.name];ax.hist(q.discounted_contribution/1e6,bins=70,density=True,histtype='step',linewidth=1.8,color=COLORS[i],label=pol.name)
    ax.axvline(0,color='black',ls='--',lw=1);ax.set(xlabel='Discounted contribution (€m)',ylabel='Probability density (modelled)',title='Distribution of discounted contribution');ax.legend();ax.grid(alpha=.15);fig.tight_layout();fig.savefig(OUT/'02_profit_distribution.png');plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5.4));
    for i,pol in enumerate(POLICIES):
        q=m[m.policy==pol.name];ax.plot(q.month,q.cumulative_contribution/1e6,color=COLORS[i],label=pol.name,lw=2)
    ax.axvspan(1,12,color='#dce6ed',alpha=.4,label='Origination window');ax.axhline(0,color='black',lw=1);ax.set(xlabel='Calendar month',ylabel='Mean cumulative nominal contribution (€m)',title='Launch economics: upfront costs and portfolio run-off');ax.legend(fontsize=8);ax.grid(alpha=.15);fig.tight_layout();fig.savefig(OUT/'03_launch_timeline.png');plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5.4));x=np.arange(4);w=.2
    for i,pol in enumerate(POLICIES):
        q=p[p.policy==pol.name];vals=[q[c].mean() for c in ['applications','affordability_pass','approved','loans']];ax.bar(x+(i-1.5)*w,vals,width=w,color=COLORS[i],label=pol.name)
    ax.set_xticks(x,['Applications','Affordability pass','Approved','Disbursed']);ax.set(ylabel='Mean expected count',title='Customer funnel — twelve-month launch');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.15);fig.tight_layout();fig.savefig(OUT/'04_customer_funnel.png');plt.close(fig)
    passed=summary[summary.passes_illustrative_gates]
    selected=passed.sort_values('mean_discounted_contribution',ascending=False).iloc[0] if not passed.empty else None
    lines=['# Research results: consumer lending launch simulation','',f'**{n:,} systematic scenarios per strategy · {len(POLICIES)} strategies · seed {seed} · synthetic EUR assumptions.**','', '## Decision question','Which illustrative launch policy maximises mean discounted contribution while keeping downside and growth risk inside assumed gates? This is a decision-support exercise, not a forecast of any lender.','', '## Results','',table(['Policy','Mean loans','Originations','Lifetime loss ratio','Mean discounted contribution','5th percentile','P(negative contribution)','P(any path breach)','Gate result'],[[r.policy,f'{r.mean_loans:,.0f}',millions(r.mean_originations),pct(r.mean_lifetime_loss_ratio),millions(r.mean_discounted_contribution),millions(r.p05_discounted_contribution),pct(r.probability_negative_contribution),pct(r.probability_any_path_breach),'Pass' if r.passes_illustrative_gates else 'Fail'] for r in summary.itertuples()]),'', '![Risk versus return](01_risk_return.png)','', '### Interpretation','']
    if selected is not None:lines.append(f"Under the stated assumptions, **{selected.policy}** has the highest mean discounted contribution among policies satisfying both illustrative probability gates. That is a conditional model result, not a recommendation to launch without validation.")
    else:lines.append('**No tested policy meets both illustrative probability gates.** Do not select the highest expected contribution as if it were risk-compliant. Recalibrate assumptions, revise the policy or stage a smaller pilot before considering launch.')
    for r in summary.itertuples():lines.extend(['',f'**{r.policy}:** Mean disbursements {r.mean_loans:,.0f}, mean original lending {millions(r.mean_originations)} and lifetime losses {millions(r.mean_lifetime_credit_loss)}. A {pct(r.mean_lifetime_loss_ratio)} mean loss ratio means roughly €{100*r.mean_lifetime_loss_ratio:.2f} of modelled lifetime principal loss per €100 advanced, averaged across paths. Mean discounted contribution is {millions(r.mean_discounted_contribution)}; the lowest 5% of outcomes average {millions(r.worst_5pct_mean)}. Probability of exceeding the lifetime loss limit is {pct(r.probability_loss_limit)} and the origination cap {pct(r.probability_volume_limit)}. First-year mean nominal contribution is {millions(r.mean_year1_contribution)}.'])
    lines+=['','## Distribution and launch economics','','![Profit distribution](02_profit_distribution.png)','','A positive average is not sufficient: the proportion of negative outcomes and the loss/volume breach frequency matter. The 5th percentile is the lower-tail cutoff, while the mean of the worst 5% measures the depth of adverse outcomes. Probabilities are conditional on synthetic shock distributions, not empirical probabilities.','', '![Launch timeline](03_launch_timeline.png)','','The product originates loans for 12 months and then runs them off until month 47. The timeline includes launch and acquisition costs immediately, interest and servicing over the loan life and modelled credit losses. This is not bank accounting profit or cash liquidity.','', '![Funnel](04_customer_funnel.png)','','Approval = conditional policy approval after an assumed affordability screen. Take-up = disbursed / approved. Higher approvals can grow the loan book but expose it to different risk bands. The repriced policy illustrates the trade-off between margin and customer take-up; demand elasticity is assumed, not measured.','', '## Deterministic stress tests','',table(['Policy','Scenario','Originations','Loss ratio','Discounted contribution'],[[r.policy,r.scenario,millions(r.originations),pct(r.lifetime_loss_ratio),millions(r.discounted_contribution)] for r in stress.itertuples()]),'', 'Reference uses all shocks = 0; downside and severe shift credit adversity, weak demand, funding pressure and recovery deterioration jointly. These are imposed stress vectors, not assigned scenario probabilities.','', '## Risk appetite and launch governance','','The illustrative gates are: lifetime principal loss above 3.5% or original lending above €65m in a path; no more than 20% of paths may breach either limit, and no more than 15% may have negative discounted contribution. Limits are synthetic policy choices, not prudential rules.','', 'A practical launch would require market research, country-specific consumer-credit requirements, affordability and underwriting validation, funding and capital planning, complaints and collections readiness, fair customer treatment, operational controls and independent model review. A controlled pilot should track conversion, first-payment default, arrears, vintage losses and customer outcomes before scaling.','', '## Controlled rollout sensitivity','','Hold the repriced balanced policy, fixed launch cost, and economic draws constant; scale applicant volumes to 50%, 65%, 80% or 100% of the original assumption. This is a volume sensitivity, not a hard cap or optimised policy.','',table(['Application scale','Mean originations','Mean discounted contribution','P(negative contribution)','P(any path breach)','Gate result'],[[pct(r.application_scale),millions(r.mean_originations),millions(r.mean_discounted_contribution),pct(r.probability_negative_contribution),pct(r.probability_any_path_breach),'Pass' if r.passes_illustrative_gates else 'Fail'] for r in scaling.itertuples()]),'', 'Lower volume reduces cap pressure but fixed costs consume more margin per loan. Compare both probability gates; if no row passes, further policy redesign or better evidence is needed rather than changing the thresholds to fit the result.','', '## Important limitations','','- Synthetic rates, segment shares, acceptance, cost, PD, LGD and macro correlations; no actual lender data.','- Expected cohort flows conditional on common macro shocks; no individual borrower simulation, arrears/cures, credit-score discrimination, default clustering beyond the common shocks, or individual affordability assessments.','- Fixed hazards and static lifetime macro factors per path; no dynamic macro time series or changes in underwriting over time.','- Instant recovery; no fees, tax, capital costs, liquidity modelling, regulatory APR or IFRS 9 ECL; discounted contribution is not equity NPV or a funding cash-flow forecast.','- No estimation, out-of-time validation or claim of empirical predictive accuracy. The four strategies are deliberately simple and do not exhaust the possible policy space.','', '## Reproducibility','','Run python run_simulation.py --paths '+str(n)+' --seed '+str(seed)+'. Tables and full path outputs are in this directory. See the project README for model definitions and equations. The script reconciles original principal to scheduled repayments, prepayments and default EAD and reconciles lifetime contribution to income and costs.']
    (OUT/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(summary.to_string(index=False));print('\nPrincipal reconciliation maximum:',p.principal_reconciliation.abs().max())
    print('Output directory:',OUT)
    return summary,stress

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--paths',type=int,default=10000);ap.add_argument('--seed',type=int,default=42);a=ap.parse_args();main(a.paths,a.seed)
