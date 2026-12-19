"""
12-month business model: Diabetes Relief (free tools) -> Autopilot $14 -> Savings Audit $39 -> Diabetes Partner $15/mo.
Monte Carlo, 5000 runs. Every rate is a LOW/TYPICAL/HIGH triangle. S = benchmark-sourced, E = our estimate.
Run: python3 store-plan/business_model.py
"""
import numpy as np
RUNS, MONTHS = 5000, 12
rng = np.random.default_rng(11)
T = lambda lo, mid, hi: rng.triangular(lo, mid, hi, RUNS)

# ---------- traffic (from funnel_sim: ~7k visitors in 6 months median with full posting plan) ----------
market = rng.lognormal(-0.3, 0.9, RUNS)                  # E: everything flops or pops together
m1 = T(300, 700, 1500) * market                          # E month-1 visitors
growth = T(1.03, 1.12, 1.25)                             # E monthly growth as pins/blog/videos pile up
visitors = np.array([m1 * growth ** m for m in range(MONTHS)]).T  # RUNS x 12

# ---------- conversions ----------
lead_rate = T(0.08, 0.18, 0.30)                          # S/E quiz opt-in (blended cold + warm traffic)
p_auto = T(0.01, 0.03, 0.07)                             # S/E lead -> Autopilot $14 (welcome series 1-8%)
p_auto_direct = T(0.002, 0.006, 0.015)                   # S visitor buys directly
p_audit = T(0.004, 0.012, 0.03)                          # E lead -> $39 audit (higher price, service)
audit_refund = T(0.15, 0.30, 0.50)                       # E money-back when savings < $39 (well-insured people)
p_partner_from_audit = T(0.10, 0.25, 0.40)               # E audit buyer -> monthly member
p_partner_from_lead = T(0.001, 0.004, 0.012)             # E lead -> member directly
churn = T(0.06, 0.10, 0.18)                              # E monthly cancel rate
PARTNER_START = 3                                        # monthly plan opens in month 4 (after 5 test audits + lawyer check)

# ---------- costs ----------
PLAN = 39.0                                              # Shopify Basic/mo (assumption; check current price)
FEE = lambda gross, n: gross * 0.029 + n * 0.30
LAWYER = T(300, 600, 1500)                               # E one-time check before the monthly service
HRS_AUDIT, HRS_MEMBER = 1.5, 0.75                        # E owner hours with Claude drafting (review + calls)

rev = np.zeros((RUNS, MONTHS)); hrs = np.zeros((RUNS, MONTHS)); members = np.zeros((RUNS, MONTHS))
leads_tot = np.zeros(RUNS); auto_tot = np.zeros(RUNS); audit_tot = np.zeros(RUNS); helped = np.zeros(RUNS)
mem = np.zeros(RUNS)
for m in range(MONTHS):
    v = visitors[:, m]; leads = v * lead_rate
    auto = leads * p_auto + v * p_auto_direct
    audits = leads * p_audit
    new_mem = (audits * p_partner_from_audit + leads * p_partner_from_lead) if m >= PARTNER_START else 0
    mem = mem * (1 - churn) + new_mem
    gross = auto * 14 + audits * 39 * (1 - audit_refund) + mem * 15
    n_tx = auto + audits + mem
    cost = PLAN + FEE(gross, n_tx) + (LAWYER if m == PARTNER_START else 0)
    rev[:, m] = gross - cost
    hrs[:, m] = (audits * HRS_AUDIT + mem * HRS_MEMBER) / 4.33
    members[:, m] = mem
    leads_tot += leads; auto_tot += auto; audit_tot += audits; helped += leads
p = lambda a: np.percentile(a, [10, 50, 90])
fmt = lambda a, pre='': ' / '.join(f'{pre}{x:,.0f}' for x in p(a))

if __name__ == '__main__':
    print(f'{RUNS} simulated years. 10th pct / MEDIAN / 90th pct\n')
    print('People reached in year 1')
    print('  Visitors                     ', fmt(visitors.sum(1)))
    print('  Took quiz + joined list       ', fmt(leads_tot))
    print('  Bought Autopilot ($14)        ', fmt(auto_tot))
    print('  Bought Savings Audit ($39)    ', fmt(audit_tot))
    print('  Diabetes Partner members, M12 ', fmt(members[:, -1]))
    print('\nMoney (after refunds, fees, $39/mo store plan, lawyer check)')
    print('  Year-1 profit                 ', fmt(rev.sum(1), '$'))
    print('  Month-12 profit               ', fmt(rev[:, -1], '$'))
    print('  Month-12 recurring (members)  ', fmt(members[:, -1] * 15, '$'))
    print('  Chance year 1 loses money     ', f'{np.mean(rev.sum(1) < 0):.0%}')
    print('\nYour time')
    print('  Hours/week needed in month 12 ', ' / '.join(f'{x:.1f}' for x in p(hrs[:, -1])))
    med = np.argsort(rev.sum(1))[RUNS // 2]
    print('\nMedian year, month by month (profit $):')
    print('  ' + '  '.join(f'M{i+1}:{rev[med, i]:,.0f}' for i in range(MONTHS)))
    print('\nWhat it takes:')
    for goal in (1000, 3000, 5000):
        need = goal / 15
        print(f'  ${goal:,}/mo from memberships alone = {need:,.0f} members (~{need*HRS_MEMBER/4.33:.0f} hrs/week)')
