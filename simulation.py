"""Illustrative consumer lending launch simulation: no real bank data or API.

Each path represents a common economic/commercial scenario. Within a path,
cohort transitions are conditional expectations, not sampled individual defaults.
"""
from dataclasses import dataclass
import numpy as np
import pandas as pd

SEGMENTS = ('Lower risk', 'Medium risk', 'Higher risk')
MIX = np.array([.45, .35, .20])
AFFORDABLE = np.array([.90, .75, .55])  # synthetic affordability-screen pass shares
PRINCIPAL = np.array([8500., 6500., 4500.])
ANNUAL_PD = np.array([.015, .040, .090])
BASE_LGD = np.array([.60, .65, .70])
BASE_TAKEUP = np.array([.68, .62, .55])
REF_RATE = np.array([.079, .109, .159])
RAMP = np.array([.55,.65,.75,.85,.95,1.,1.,1.05,1.10,1.10,1.15,1.15])
TERM = 36
ORIG_MONTHS = 12
HORIZON = TERM + ORIG_MONTHS - 1
BASE_APPS = 2500
FIXED_LAUNCH_COST = 900_000.
APP_COST = 12.
ORIG_COST = 50.
SERVICE_COST = 4.
BASE_FUNDING = .03
BASE_PREPAY = .08  # annual conditional probability, after default event
DISCOUNT = .08

@dataclass(frozen=True)
class Policy:
    name: str
    approve: tuple[float, float, float]  # conditional on passing affordability screen
    rate: tuple[float, float, float]     # nominal annual interest rates, no fees

POLICIES = [
    Policy('Cautious pilot', (.80,.35,0.), (.079,.109,.159)),
    Policy('Balanced launch', (.90,.65,.15), (.079,.109,.159)),
    Policy('Growth launch', (.98,.90,.55), (.079,.109,.159)),
    Policy('Repriced balanced', (.90,.65,.15), (.089,.119,.169)),
]
GATES = {'loss_ratio': .035, 'max_originations': 65_000_000., 'max_loss_probability': .15,
         'max_path_breach_probability': .20}

# Correlated standard normal factors: common credit adversity, weak demand,
# funding pressure and recovery deterioration. Correlation is assumed, not estimated.
CORR = np.array([[1., .50,.40,.65],[.50,1.,.25,.35],[.40,.25,1.,.30],[.65,.35,.30,1.]])


def shocks(n=10000, seed=42):
    if n < 1:
        raise ValueError('n must be positive')
    return np.random.default_rng(seed).multivariate_normal(np.zeros(4), CORR, size=n)


def payment_schedule(rates, principal=PRINCIPAL, term=TERM):
    """Scheduled monthly payment, opening balance, principal and interest per loan."""
    r=np.asarray(rates)/12
    principal=np.asarray(principal,dtype=float)
    pmt=np.divide(principal*r,1-(1+r)**(-term),out=principal/term,where=r!=0)
    balance=principal.copy(); records=[]
    for _ in range(term):
        interest=balance*r
        paid=np.minimum(balance,pmt-interest)
        records.append((balance.copy(),paid.copy(),interest.copy()))
        balance=np.maximum(balance-paid,0)
    return pmt,records


def annual_to_monthly(p):
    return 1-np.power(1-np.clip(p,0,.999),1/12)


def simulate(policy, z, application_scale=1.):
    """Simulate a 12-month launch and full 36-month amortisation of each cohort.

    z columns are systematic shocks; all are constant across each path's lifetime.
    Defaults occur at month start; recoveries are instantaneous. Prepayments occur
    after defaults and before instalments. Funding charged on opening balance.
    Returns path metrics and mean calendar-month/cohort cashflow summaries.
    """
    z=np.asarray(z,dtype=float)
    if z.ndim!=2 or z.shape[1]!=4 or not np.isfinite(z).all():
        raise ValueError('Expected finite n × 4 shocks')
    if len(policy.approve)!=3 or len(policy.rate)!=3 or not all(0<=v<=1 for v in policy.approve) or not all(0<=v<=.35 for v in policy.rate):
        raise ValueError('Invalid policy')
    if not np.isfinite(application_scale) or application_scale < 0:
        raise ValueError('Application scale must be nonnegative and finite')
    n=len(z); rates=np.asarray(policy.rate)
    demand=np.exp(-.18*z[:,1]-.5*.18**2)
    funding=np.clip(BASE_FUNDING+.009*z[:,2],.002,.09)
    annual_pd=np.clip(ANNUAL_PD[None,:]*np.exp(.45*z[:,0,None]),.001,.60)
    lgd=np.clip(BASE_LGD[None,:]+.07*z[:,3,None],.15,.95)
    # Stress also reduces affordability pass rates. This is a segment-level proxy,
    # not an actual income/expenditure underwriting model.
    affordable=np.clip(AFFORDABLE[None,:]-.035*z[:,0,None],.15,.99)
    takeup=np.clip(BASE_TAKEUP[None,:]-.030*(rates-REF_RATE)[None,:]*100-.025*z[:,1,None],.10,.95)
    apps=BASE_APPS*application_scale*demand[:,None,None]*RAMP[None,:,None]*MIX[None,None,:]
    eligible=apps*affordable[:,None,:]
    approved=eligible*np.array(policy.approve)[None,None,:]
    loans=approved*takeup[:,None,:]
    originations=(loans*PRINCIPAL).sum(axis=(1,2))
    defaults=np.zeros(n); loss=np.zeros(n); interest_total=np.zeros(n); funding_total=np.zeros(n); service_total=np.zeros(n)
    recovered=np.zeros(n); principal_paid=np.zeros(n); prepaid_principal=np.zeros(n); default_ead=np.zeros(n)
    calendar=np.zeros((n,HORIZON)); calendar_loss=np.zeros((n,HORIZON)); calendar_bal=np.zeros((n,HORIZON)); calendar_orig=np.zeros((n,HORIZON))
    calendar[:,0]-=FIXED_LAUNCH_COST
    acquisition=(apps*APP_COST+loans*ORIG_COST).sum(axis=2)
    calendar[:,:ORIG_MONTHS]-=acquisition
    calendar_orig[:,:ORIG_MONTHS]=(loans*PRINCIPAL).sum(axis=2)
    surviving=loans.copy()
    _,schedule=payment_schedule(rates)
    dp=annual_to_monthly(annual_pd)[:,None,:]
    pp=annual_to_monthly(np.clip(BASE_PREPAY-.015*z[:,0],.01,.30))[:,None,None]
    for age,(opening,principal,interest) in enumerate(schedule):
        bal=surviving*opening
        defaulted=surviving*dp
        ead=defaulted*opening
        prepay=(surviving-defaulted)*pp
        paying=surviving-defaulted-prepay
        cred_loss=ead*lgd[:,None,:]
        earned=paying*interest
        cost=bal*funding[:,None,None]/12
        servicing=surviving*SERVICE_COST
        net=earned-cost-servicing-cred_loss
        sl=slice(age,age+ORIG_MONTHS)
        calendar[:,sl]+=net.sum(axis=2)
        calendar_loss[:,sl]+=cred_loss.sum(axis=2)
        calendar_bal[:,sl]+=bal.sum(axis=2)
        defaults+=defaulted.sum(axis=(1,2)); loss+=cred_loss.sum(axis=(1,2))
        interest_total+=earned.sum(axis=(1,2)); funding_total+=cost.sum(axis=(1,2)); service_total+=servicing.sum(axis=(1,2))
        recovered+=(ead-cred_loss).sum(axis=(1,2)); default_ead+=ead.sum(axis=(1,2))
        principal_paid+=(paying*principal).sum(axis=(1,2)); prepaid_principal+=(prepay*opening).sum(axis=(1,2))
        surviving=paying
    # Month 1 launch cost is at t=0; other contributions at month end.
    discount=(1+DISCOUNT)**(np.arange(1,HORIZON+1)/12)
    pv=((calendar + np.pad(np.full((n,1),FIXED_LAUNCH_COST),((0,0),(0,HORIZON-1))))/discount).sum(axis=1)-FIXED_LAUNCH_COST
    profit=calendar.sum(axis=1)
    total_apps=apps.sum(axis=(1,2)); total_eligible=eligible.sum(axis=(1,2)); total_approved=approved.sum(axis=(1,2)); total_loans=loans.sum(axis=(1,2))
    div=lambda a,b: np.divide(a,b,out=np.zeros_like(a),where=b>0)
    metrics=pd.DataFrame({'policy':policy.name,'applications':total_apps,'affordability_pass':total_eligible,'approved':total_approved,'loans':total_loans,
      'approval_rate':div(total_approved,total_apps),'takeup_rate':div(total_loans,total_approved),'originations':originations,
      'interest_income':interest_total,'funding_cost':funding_total,'service_cost':service_total,'acquisition_cost':acquisition.sum(axis=1),'fixed_launch_cost':FIXED_LAUNCH_COST,
      'lifetime_credit_loss':loss,'lifetime_loss_ratio':div(loss,originations),'lifetime_default_rate':div(defaults,total_loans),
      'contribution':profit,'discounted_contribution':pv,'peak_opening_ead':calendar_bal.max(axis=1),'year1_credit_loss':calendar_loss[:,:12].sum(axis=1),
      'year1_contribution':calendar[:,:12].sum(axis=1),'recovered_principal':recovered,'default_ead':default_ead,'scheduled_principal':principal_paid,'prepaid_principal':prepaid_principal,
      'principal_reconciliation':originations-principal_paid-prepaid_principal-default_ead,
      'profit_reconciliation':profit-(interest_total-funding_total-service_total-acquisition.sum(axis=1)-FIXED_LAUNCH_COST-loss)})
    monthly=pd.DataFrame({'month':np.arange(1,HORIZON+1),'policy':policy.name,'originations':calendar_orig.mean(axis=0),'opening_ead':calendar_bal.mean(axis=0),'credit_loss':calendar_loss.mean(axis=0),'contribution':calendar.mean(axis=0),'cumulative_contribution':calendar.mean(axis=0).cumsum()})
    segment=pd.DataFrame({'policy':policy.name,'segment':SEGMENTS,'applications':apps.sum(axis=1).mean(axis=0),'affordability_pass':eligible.sum(axis=1).mean(axis=0),'approved':approved.sum(axis=1).mean(axis=0),'loans':loans.sum(axis=1).mean(axis=0),'originations':(loans*PRINCIPAL).sum(axis=1).mean(axis=0),'nominal_annual_rate':rates})
    return metrics,monthly,segment


def summarise(df):
    pv=df.discounted_contribution
    breach=(df.lifetime_loss_ratio>GATES['loss_ratio']) | (df.originations>GATES['max_originations'])
    q=pv.quantile(.05)
    return dict(policy=df.policy.iloc[0],mean_loans=df.loans.mean(),mean_approval_rate=df.approval_rate.mean(),mean_originations=df.originations.mean(),
                mean_lifetime_loss_ratio=df.lifetime_loss_ratio.mean(),mean_lifetime_credit_loss=df.lifetime_credit_loss.mean(),mean_discounted_contribution=pv.mean(),
                p05_discounted_contribution=q,p95_discounted_contribution=pv.quantile(.95),worst_5pct_mean=pv[pv<=q].mean(),
                probability_negative_contribution=(pv<0).mean(),probability_loss_limit=(df.lifetime_loss_ratio>GATES['loss_ratio']).mean(),probability_volume_limit=(df.originations>GATES['max_originations']).mean(),
                probability_any_path_breach=breach.mean(),mean_year1_contribution=df.year1_contribution.mean(),
                passes_illustrative_gates=bool((pv<0).mean()<=GATES['max_loss_probability'] and breach.mean()<=GATES['max_path_breach_probability']))
