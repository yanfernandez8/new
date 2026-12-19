"""
Reach + funnel Monte Carlo for T1D Autopilot (26 weeks).
Every rate is drawn from a LOW/TYPICAL/HIGH triangle. S = sourced benchmark, E = estimate (no data found).
Sources: Unbounce/Leadpages (opt-in), MailerLite/Omnisend (email), Retainful/Cordial (welcome-series purchase),
Socialinsider/Metricool (TikTok), Breakthrough T1D (audience). See store-plan/funnel-sim-results.md.
Run: python3 store-plan/funnel_sim.py
"""
import numpy as np

RUNS, WEEKS = 4000, 26
rng = np.random.default_rng(7)
T = lambda lo, mid, hi, n=RUNS: rng.triangular(lo, mid, hi, n)

PLAN_COST_MO = 39.0     # Shopify Basic, monthly billing (assumption — check current pricing; Starter plan is ~$5)
FEE_PCT, FEE_FIXED = 0.029, 0.30

def run(front='finder', price=19, video=False, channels=('tiktok', 'pins', 'community', 'seo')):
    # ---------- reach (visitors per run over 26 weeks) ----------
    weeks = np.arange(WEEKS)
    cold = np.zeros(RUNS); warm = np.zeros(RUNS)
    if 'tiktok' in channels:                       # 7 faceless videos/week
        med_views = T(150, 800, 3000)                # E (new account; TikTok reach fell ~48% in 2026)
        ctr = T(0.002, 0.0075, 0.02)                 # E views -> link click
        views = med_views[:, None, None] * rng.lognormal(0, 1.2, (RUNS, WEEKS, 7))
        cold += views.sum(axis=(1, 2)) * ctr
    if 'pins' in channels:                         # 10 pins/week, pins keep earning (compounding)
        imp = T(30, 200, 1500)                       # E per pin per week once live
        ctr = T(0.002, 0.005, 0.015)                 # E
        live_pins = 10 * (weeks + 1)
        cold += (imp[:, None] * live_pins[None, :] * 0.25).sum(1) * ctr   # each live pin keeps ~25% of launch reach
    if 'community' in channels:                    # 1 honest post/week, rotating groups, owner approves each (more = spam bans)
        views = T(100, 800, 4000)                    # E
        ctr = T(0.01, 0.02, 0.05)                    # E
        warm += views * ctr * 1 * WEEKS
    if 'seo' in channels:                          # blog posts; Google takes ~3 months
        m6 = T(50, 300, 1500)                        # E monthly visits by month 6
        ramp = np.clip((weeks - 12) / 14, 0, 1)
        warm += (m6[:, None] / 4.3 * ramp[None, :]).sum(1)
    # Market/execution factor: if people just don't care about this product, EVERY channel flops together.
    market = rng.lognormal(-0.3, 0.9, RUNS)          # E: median 0.74x, ~10% of launches get <0.25x
    cold *= market; warm *= market
    visitors = cold + warm

    # ---------- front door ----------
    if front == 'finder':     # "Free Insulin Savings Finder"
        opt = cold * T(0.03, 0.08, 0.15) + warm * T(0.10, 0.20, 0.30)          # S (Unbounce/Leadpages) / E warm
        personal = np.ones(RUNS)
    else:                     # "Diabetes Relief: tell us your #1 headache" quiz -> routed to the right fix
        opt = cold * T(0.06, 0.15, 0.30) + warm * T(0.15, 0.30, 0.45)          # E (quiz vendors claim 30-40%)
        personal = T(1.0, 1.3, 1.8)                                             # E personalized emails convert better
    subs = opt

    # ---------- email sequence (5 emails) ----------
    open_rate = T(0.30, 0.40, 0.55)                  # S welcome/health
    click = T(0.007, 0.015, 0.03)                    # S
    unsub = T(0.001, 0.002, 0.005)                   # S per email
    price_mult = {19: 1.0, 14: T(1.1, 1.25, 1.4), 9: T(1.3, 1.5, 1.8)}[price]   # E (no data; A/B test it)
    p_buy_seq = np.clip(T(0.01, 0.02, 0.08) * personal * price_mult, 0, 0.25)   # S (vendor) welcome-series purchase
    email_buyers = subs * p_buy_seq
    list_left = subs * (1 - p_buy_seq) * (1 - unsub) ** 5
    email_buyers += list_left * np.clip(T(0.001, 0.003, 0.01) * price_mult, 0, 0.05) * 3   # monthly newsletter, ~3 months avg
    direct = (visitors - subs) * np.clip(T(0.003, 0.008, 0.02) * price_mult, 0, 0.1)        # S (Shopify 1.4% is all stores; new store lower)
    buyers = email_buyers + direct

    # ---------- getting them INTO the program ----------
    setup_ok = T(0.30, 0.55, 0.80)                   # E — Google "unverified app" screen is the big leak
    if video: setup_ok = np.clip(setup_ok + T(0.05, 0.12, 0.20), 0, 0.92)   # E screen-recorded walkthrough
    refund = buyers * (setup_ok * T(0.01, 0.04, 0.10) + (1 - setup_ok) * T(0.2, 0.4, 0.6))
    active = buyers * setup_ok * T(0.25, 0.40, 0.60)  # E still using after 30 days
    referrals = active * T(0.01, 0.04, 0.10) * (1 + 0.5)   # E each active user brings buyers; half compound
    buyers = buyers + referrals
    refund += referrals * 0.05
    active += referrals * setup_ok * 0.4

    gross = buyers * price
    fees = buyers * (price * FEE_PCT + FEE_FIXED)
    net = gross - refund * price - fees
    profit_basic = net - PLAN_COST_MO * 6
    return dict(visitors=visitors, subs=subs, opens=subs * open_rate * 5, clicks=subs * click * 5, buyers=buyers,
                setup=buyers * setup_ok, active=active, refunds=refund, revenue=net, profit=profit_basic)

def pct(a): return np.percentile(a, [10, 50, 90])

VARIANTS = [
    ('A  Free Savings Finder, $19',                   dict(front='finder', price=19)),
    ('B  "Diabetes Relief" quiz, $19',                dict(front='quiz', price=19)),
    ('C  Quiz, $14',                                  dict(front='quiz', price=14)),
    ('D  Quiz, $14, setup video',                     dict(front='quiz', price=14, video=True)),
    ('E  Quiz, $9, setup video',                      dict(front='quiz', price=9, video=True)),
    ('F  D but TikTok only',                          dict(front='quiz', price=14, video=True, channels=('tiktok',))),
    ('G  D but community + blog only',                dict(front='quiz', price=14, video=True, channels=('community', 'seo'))),
]

if __name__ == '__main__':
    print(f'{RUNS} simulated launches x {WEEKS} weeks each. Numbers = 10th pct / MEDIAN / 90th pct.\n')
    print(f'{"Variant":42} {"Visitors":>18} {"Emails":>16} {"Buyers":>14} {"Using it":>13} {"Net $":>18} {"Profit after $39/mo plan":>26}')
    results = {}
    for name, kw in VARIANTS:
        r = run(**kw); results[name] = r
        f = lambda k: '/'.join(f'{x:,.0f}' for x in pct(r[k]))
        print(f'{name:42} {f("visitors"):>18} {f("subs"):>16} {f("buyers"):>14} {f("active"):>13} {f("revenue"):>18} {f("profit"):>26}')
    best = results['D  Quiz, $14, setup video']
    print('\nMedian funnel for D (6 months):')
    for k, label in [('visitors', 'visitors'), ('subs', 'joined email list via quiz'), ('opens', 'email opens'),
                     ('clicks', 'email clicks'), ('buyers', 'buyers'), ('setup', 'got past Google warning'),
                     ('active', 'still using at 30 days'), ('refunds', 'refunds')]:
        print(f'  {label:30} {np.median(best[k]):8,.0f}')
    print(f"\nChance D profits after a $39/mo plan: {np.mean(best['profit'] > 0):.0%}   "
          f"| on a ~$5/mo plan: {np.mean(best['revenue'] - 30 > 0):.0%}")
    lift = np.median(results['B  "Diabetes Relief" quiz, $19']['buyers']) / np.median(results['A  Free Savings Finder, $19']['buyers'])
    print(f'Quiz vs plain finder: {lift:.1f}x buyers (median)')
    for name in VARIANTS:
        pass
    sens = {}
    for name, kw in VARIANTS:
        sens[name] = np.median(results[name]['revenue'])
    print('Best median net revenue:', max(sens, key=sens.get))
