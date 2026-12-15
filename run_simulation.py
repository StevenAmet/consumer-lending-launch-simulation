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
    ax.axvline(GATES['loss_ratio']*100,color='#7b8791',ls='--',lw=1,label='Assumed credit-loss limit (3.5%)');ax.axhline(0,color='#7b8791',lw=1)
    ax.set(xlabel='Credit losses per €100 originally lent (%)',ylabel='Product contribution in today’s money (€m)',title='How loan losses and product earnings vary across possible futures');ax.legend(fontsize=8,loc='best');ax.grid(alpha=.15);fig.tight_layout();fig.savefig(OUT/'01_risk_return.png');plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5.4));
    for i,pol in enumerate(POLICIES):
        q=p[p.policy==pol.name];ax.hist(q.discounted_contribution/1e6,bins=70,density=True,histtype='step',linewidth=1.8,color=COLORS[i],label=pol.name)
    ax.axvline(0,color='black',ls='--',lw=1);ax.set(xlabel='Product contribution in today’s money (€m)',ylabel='Relative frequency (density)',title='How often the product makes or loses money');ax.legend();ax.grid(alpha=.15);fig.tight_layout();fig.savefig(OUT/'02_profit_distribution.png');plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5.4));
    for i,pol in enumerate(POLICIES):
        q=m[m.policy==pol.name];ax.plot(q.month,q.cumulative_contribution/1e6,color=COLORS[i],label=pol.name,lw=2)
    ax.axvspan(1,12,color='#dce6ed',alpha=.4,label='New loans paid out');ax.axhline(0,color='black',lw=1);ax.set(xlabel='Calendar month',ylabel='Average total contribution so far (€m)',title='When the lending product starts to earn money');ax.legend(fontsize=8);ax.grid(alpha=.15);fig.tight_layout();fig.savefig(OUT/'03_launch_timeline.png');plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5.4));x=np.arange(4);w=.2
    for i,pol in enumerate(POLICIES):
        q=p[p.policy==pol.name];vals=[q[c].mean() for c in ['applications','affordability_pass','approved','loans']];ax.bar(x+(i-1.5)*w,vals,width=w,color=COLORS[i],label=pol.name)
    ax.set_xticks(x,['Applications','Pass affordability','Approved','Loan paid out']);ax.set(ylabel='Mean expected count',title='Customer funnel — twelve-month launch');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.15);fig.tight_layout();fig.savefig(OUT/'04_customer_funnel.png');plt.close(fig)
    passed=summary[summary.passes_illustrative_gates]
    selected=passed.sort_values('mean_discounted_contribution',ascending=False).iloc[0] if not passed.empty else None
    lines=['# Research results: consumer lending launch simulation','',f'**{n:,} systematic scenarios per strategy · {len(POLICIES)} strategies · seed {seed} · synthetic EUR assumptions.**','', '## Decision question','Which lending approach makes the most money after modelled costs and loan losses, while staying within our assumed risk limits? This is a learning exercise using fictional inputs, not a forecast of any lender.','', '## Results','',"Before reading the table: one simulated future (a path) is one set of possible economic conditions, covering the whole launch and repayment period. A loss-making future means the product earns less than its modelled costs and credit losses, after discounting. A credit loss is the unpaid portion of a loan that is not recovered; a product can incur credit losses and still make money overall. Exceeding either risk limit means lending above €65m, lifetime credit losses above 3.5% of original lending, or both. For example, an 8.8% chance of making a loss means 880 out of 10,000 simulated futures — not 880 customers. Contribution is expressed in today's money using an assumed 8% discount rate. See the [plain-English glossary](../README.md#understand-the-results--no-credit-risk-background-needed).",'',table(['Policy','Average loans','Money lent','Credit-loss rate','Average contribution (today’s €)','Result near worst 5%','Chance of making a loss','Chance of exceeding either risk limit','Meets both rules?'],[[r.policy,f'{r.mean_loans:,.0f}',millions(r.mean_originations),pct(r.mean_lifetime_loss_ratio),millions(r.mean_discounted_contribution),millions(r.p05_discounted_contribution),pct(r.probability_negative_contribution),pct(r.probability_any_path_breach),'Pass' if r.passes_illustrative_gates else 'Fail'] for r in summary.itertuples()]),'', '![Risk versus return](01_risk_return.png)','', '### Interpretation','']
    if selected is not None:lines.append(f"Under the stated assumptions, **{selected.policy}** has the highest mean discounted contribution among policies satisfying both illustrative probability gates. That is a conditional model result, not a recommendation to launch without validation.")
    else:lines.append('**None of the four lending approaches meets both launch rules.** The most profitable approach on average is not necessarily the safest or most suitable. Test a revised or smaller launch and check the assumptions against real evidence before deciding.')
    for r in summary.itertuples():lines.extend(['',f'**{r.policy}:** Average number of loans paid out: {r.mean_loans:,.0f}, average money lent {millions(r.mean_originations)} and unrecovered loan principal over the loans’ full lives {millions(r.mean_lifetime_credit_loss)}. A {pct(r.mean_lifetime_loss_ratio)} average credit-loss rate means about €{100*r.mean_lifetime_loss_ratio:.2f} of unrecovered loan principal per €100 lent, averaged across simulated futures. Average contribution in today’s money is {millions(r.mean_discounted_contribution)}; the worst 5% of simulated results average {millions(r.worst_5pct_mean)}. The chance of exceeding the 3.5% credit-loss limit is {pct(r.probability_loss_limit)} and the chance of exceeding the €65m lending limit is {pct(r.probability_volume_limit)}. Average first-year contribution, before discounting, is {millions(r.mean_year1_contribution)}.'])
    lines+=['','## Distribution and launch economics','','![Profit distribution](02_profit_distribution.png)','','A positive average can hide bad outcomes. The chart shows how often the product makes or loses money in the simulated futures. About 5% of outcomes are at or below the 5th-percentile result; averaging those worst outcomes shows how large losses could be in difficult conditions. These percentages describe the model, not measured real-world chances.','', '![Launch timeline](03_launch_timeline.png)','','New loans are paid out during the first 12 months. The model then follows borrowers as they repay their loans, with the final scheduled repayments in month 47. Launch and customer-acquisition costs arise early; interest income, servicing costs and credit losses build up over time. The chart is a simplified product contribution measure, not bank accounting profit or cash available.','', '![Funnel](04_customer_funnel.png)','','Not every applicant receives a loan. First, an assumed affordability check estimates who can manage repayments. Some are then approved under the lending policy, and some approved customers decide to borrow. Take-up is the share of approved customers who actually receive a loan. Higher approvals may increase lending and credit losses; higher interest rates may improve earnings but discourage some customers. The model assumes these effects; it does not estimate them from real data.','', '## What happens in a difficult economy? (Stress tests)','',table(['Policy','Economic conditions','Money lent','Credit-loss rate','Contribution (today’s €)'],[[r.policy,r.scenario,millions(r.originations),pct(r.lifetime_loss_ratio),millions(r.discounted_contribution)] for r in stress.itertuples()]),'', 'Reference means the starting economic assumptions. Downside and Severe mean increasingly difficult conditions: more borrowers default, fewer customers apply, funding becomes more expensive and less money is recovered. These are deliberately chosen examples, not estimates of how likely those conditions are.','', '## The rules for deciding whether to launch','','Rule 1: no more than 15% of simulated futures may lose money overall (negative discounted contribution). Rule 2: no more than 20% may exceed either of two limits: €3.50 of credit losses per €100 originally lent, or €65m of total new lending. A future that exceeds both limits is counted only once. Both rules must be met. These are fictional launch rules, not regulatory requirements.','', 'A practical launch would require market research, country-specific consumer-credit requirements, affordability and underwriting validation, funding and capital planning, complaints and collections readiness, fair customer treatment, operational controls and independent model review. A controlled pilot should track conversion, first-payment default, arrears, vintage losses and customer outcomes before scaling.','', '## Would a smaller launch work better?','','Keep the higher-price balanced strategy, €900,000 launch cost and economic conditions unchanged, but test attracting 50%, 65%, 80% or 100% of the planned applicants. This is a smaller-launch experiment, not an enforced cap or a search of every possible strategy.','',table(['Share of planned applicants','Average money lent','Average contribution (today’s €)','Chance of making a loss','Chance of exceeding either risk limit','Meets both rules?'],[[pct(r.application_scale),millions(r.mean_originations),millions(r.mean_discounted_contribution),pct(r.probability_negative_contribution),pct(r.probability_any_path_breach),'Pass' if r.passes_illustrative_gates else 'Fail'] for r in scaling.itertuples()]),'', 'Lending less makes exceeding the lending limit less likely, but the same upfront launch cost has to be covered by fewer loans. A smaller launch therefore does not automatically solve both problems. Compare both rules, and test a different product design if neither is satisfied.','', '## Important limitations','','- Synthetic rates, segment shares, acceptance, cost, PD, LGD and macro correlations; no actual lender data.','- Expected cohort flows conditional on common macro shocks; no individual borrower simulation, arrears/cures, credit-score discrimination, default clustering beyond the common shocks, or individual affordability assessments.','- Fixed hazards and static lifetime macro factors per path; no dynamic macro time series or changes in underwriting over time.','- Instant recovery; no fees, tax, capital costs, liquidity modelling, regulatory APR or IFRS 9 ECL; discounted contribution is not equity NPV or a funding cash-flow forecast.','- No estimation, out-of-time validation or claim of empirical predictive accuracy. The four strategies are deliberately simple and do not exhaust the possible policy space.','', '## Reproducibility','','Run python run_simulation.py --paths '+str(n)+' --seed '+str(seed)+'. Tables and full path outputs are in this directory. See the project README for model definitions and equations. The script reconciles original principal to scheduled repayments, prepayments and default EAD and reconciles lifetime contribution to income and costs.']
    (OUT/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(summary.to_string(index=False));print('\nPrincipal reconciliation maximum:',p.principal_reconciliation.abs().max())
    print('Output directory:',OUT)
    return summary,stress

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--paths',type=int,default=10000);ap.add_argument('--seed',type=int,default=42);a=ap.parse_args();main(a.paths,a.seed)
