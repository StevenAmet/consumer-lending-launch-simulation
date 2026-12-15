import numpy as np
import pytest
from simulation import *


def test_seed_and_covariance():
    z=shocks(20,42)
    assert np.array_equal(z,shocks(20,42))
    assert np.linalg.eigvalsh(CORR).min()>0


def test_amortisation_and_hazards():
    p,s=payment_schedule(REF_RATE)
    assert np.allclose(sum(x[1] for x in s),PRINCIPAL)
    assert np.allclose(p,s[0][1]+s[0][2])
    assert np.allclose(1-(1-annual_to_monthly(ANNUAL_PD))**12,ANNUAL_PD)
    p0,s0=payment_schedule(np.zeros(3))
    assert np.allclose(p0,PRINCIPAL/TERM)
    assert np.allclose(sum(x[1] for x in s0),PRINCIPAL)


@pytest.mark.parametrize('policy',POLICIES)
def test_reconciliation(policy):
    r,m,s=simulate(policy,shocks(50,123))
    assert len(m)==47 and len(s)==3
    assert r.principal_reconciliation.abs().max()<1e-5
    assert r.profit_reconciliation.abs().max()<1e-5
    assert (r.applications>=r.affordability_pass).all()
    assert (r.affordability_pass>=r.approved).all()
    assert (r.approved>=r.loans).all()
    assert (r.lifetime_credit_loss>=0).all()
    assert (r.lifetime_credit_loss<=r.default_ead).all()
    assert np.isclose(m.originations.sum(),r.originations.mean())
    assert np.isclose(m.contribution.sum(),r.contribution.mean())
    assert np.isclose(s.originations.sum(),r.originations.mean())
    assert m.loc[m.month>12,'originations'].eq(0).all()
    assert r.discounted_contribution.notna().all()


def test_credit_stress_and_pricing():
    z=np.array([[0,0,0,0],[2,2,2,2]])
    p,_,_=simulate(POLICIES[1],z)
    q,_,_=simulate(POLICIES[-1],z)
    assert p.lifetime_loss_ratio.iloc[1]>p.lifetime_loss_ratio.iloc[0]
    assert p.discounted_contribution.iloc[1]<p.discounted_contribution.iloc[0]
    assert (q.loans<p.loans).all()
    assert (q.approved==p.approved).all()


def test_scale_and_no_loans():
    z=shocks(10)
    p,_,_=simulate(POLICIES[-1],z)
    q,_,_=simulate(POLICIES[-1],z,application_scale=.5)
    assert np.allclose(q.originations,.5*p.originations)
    assert np.allclose(q.discounted_contribution+FIXED_LAUNCH_COST,.5*(p.discounted_contribution+FIXED_LAUNCH_COST))
    no,_,_=simulate(POLICIES[0],z,application_scale=0)
    assert no.originations.eq(0).all()
    assert no.discounted_contribution.eq(-FIXED_LAUNCH_COST).all()
    with pytest.raises(ValueError):simulate(POLICIES[0],z,application_scale=-1)
