"""90-day Monte Carlo: $10 start, organic TikTok traffic -> Shopify store.
All traffic/conversion numbers are ASSUMPTIONS (typical ranges for new
accounts), not guarantees. Edit them and re-run."""
import numpy as np
rng = np.random.default_rng(42)
N, DAYS = 20_000, 90
VIDEOS_PER_DAY = 2
SHOPIFY_PLAN = 3.00          # $1/mo x 3 months trial offer
FEE = lambda p: p * 0.029 + 0.30   # Shopify Payments per order

ideas = {
 # name: (price, unit cost, store conversion low/high, interest multiplier)
 "Digital: budget/side-hustle planner ($12)": (12, 0.00, 0.015, 0.035, 1.0),
 "Digital: Notion/Canva template pack ($19)":  (19, 0.00, 0.010, 0.025, 0.8),
 "POD: niche hoodie ($45, base ~$22)":         (45, 22.19, 0.008, 0.018, 1.0),
 "POD: niche tee ($28, base ~$12)":            (28, 11.92, 0.010, 0.022, 1.0),
}

def views(n):
    # most videos ~200-500 views; ~1 in 150 pops off (10k-200k)
    v = rng.lognormal(np.log(300), 0.9, n)
    viral = rng.random(n) < 1/150
    v[viral] = rng.lognormal(np.log(30_000), 1.0, viral.sum())
    return v

print(f"{N:,} simulated 90-day runs per idea, {VIDEOS_PER_DAY} TikToks/day\n")
print(f"{'Idea':45} {'bad(10%)':>9} {'typical':>9} {'good(90%)':>10} {'1st sale≤14d':>13} {'lost $':>7}")
for name,(price,cost,cl,ch,mult) in ideas.items():
    profit = np.empty(N); first14 = 0
    for i in range(N):
        v = views(DAYS*VIDEOS_PER_DAY).reshape(DAYS, VIDEOS_PER_DAY).sum(1)
        ctr = rng.uniform(0.004, 0.012) * mult        # viewers who tap the link
        conv = rng.uniform(cl, ch)                     # visitors who buy
        orders = rng.poisson(v * ctr * conv)
        if orders[:14].sum() > 0: first14 += 1
        profit[i] = orders.sum() * (price - cost - FEE(price)) - SHOPIFY_PLAN
    p10,p50,p90 = np.percentile(profit,[10,50,90])
    print(f"{name:45} {p10:9.0f} {p50:9.0f} {p90:10.0f} {first14/N:12.0%} {np.mean(profit<0):7.0%}")
print("\nProfit in USD after product cost, payment fees and $3 Shopify plan.")
print("After the 3-month offer, Shopify Basic is ~$39/mo — you need sales by then.")
