# T1D Autopilot — simulation results (2026-12-19)

## 1. Does the product work? (`node t1d-autopilot/test/unit.test.js`, `node t1d-autopilot/test/sim.js`)
- 18/18 feature tests pass: alerts, caregiver emails, phone reminders, order tracking, expirations, check-ups, travel, savings finder, letters, emergency card, junk input, on/off.
- 6-month Monte Carlo, 200 fake users per group (sensors fail early, 3–7 day shipping, people forget alerts):

| Kit | Person | Days without supplies — no Autopilot | With Autopilot | Emails/mo |
|---|---|---|---|---|
| Pump + CGM | On-it | 19.2 | 0.8 | 3.3 |
| Pump + CGM | Procrastinator | 47.1 | 2.0 | 8.9 |
| Pump + CGM | Forgetful (like owner) | 44.2 | 4.9 | 11.6 |
| Pens + CGM | On-it | 0.2 | 0.3 | 2.4 |
| Pens + CGM | Procrastinator | 18.8 | 1.3 | 6.0 |
| Pens + CGM | Forgetful | 23.9 | 2.1 | 7.7 |

**About 92% fewer days without supplies** (avg 25.6 → 1.9). The "no Autopilot" behavior is our assumption about how people act, not measured data.

Bugs the simulation caught and we fixed:
1. Fixed 10/7/3-day warnings were too late for 3–7-day mail-order shipping → alerts are now timed from each item's delivery time, with a daily "ORDER TODAY" nag and a "did it arrive?" check.
2. Counting the opened unit makes people run out more than having no tool (15–46 days) → the column now says "Unopened on hand (NOT the one you are using)".
3. A double overdue alert for check-ups → fixed.

## 2. Will people find it, join, and buy? (`python3 store-plan/funnel_sim.py`)
4,000 simulated launches × 26 weeks. Assumes the FULL posting plan for 6 months: 7 faceless videos + 10 pins + 1 community post per week, plus blog posts. Rates are benchmark ranges (several are vendor numbers that run high; several are our estimates — see the script). Results show 10th percentile / median / 90th percentile.

| Variant | Buyers | Still using at 30 days | Net $ after refunds and fees |
|---|---|---|---|
| A Free Savings Finder, $19 | 29 / 108 / 397 | 6 / 24 / 91 | $413 / $1,542 / $5,618 |
| **B "Diabetes Relief" quiz, $19** | 41 / 147 / 540 | 9 / 33 / 123 | **$586 / $2,083 / $7,663** |
| C Quiz, $14 | 50 / 184 / 692 | 10 / 41 / 158 | $519 / $1,918 / $7,169 |
| D Quiz, $14, setup video | 49 / 181 / 689 | 13 / 50 / 193 | $537 / $1,984 / $7,668 |
| E Quiz, $9, setup video | 65 / 227 / 829 | 17 / 62 / 235 | $444 / $1,588 / $5,840 |
| F TikTok only | 16 / 70 / 309 | | $171 / $765 / $3,399 |
| G Community + blog only | 11 / 45 / 168 | | $125 / $493 / $1,827 |

What it says:
- **The "tell us your problem" quiz beats a plain freebie: about 1.4× the buyers** (assumption-driven; vendor quiz data, our estimate).
- **Use all channels together.** Any single channel alone is weak.
- **Google's "unverified app" warning is the biggest leak:** about a third of buyers never finish setup, and only about 1 in 4 buyers is still using it after 30 days. A setup video helps. A no-script "Lite" version, or getting the app verified by Google, would help more.
- $19 vs $14: about the same money; $14 gets more users (better for word of mouth). **A/B test it for real.**
- **Honest caveat:** the model still can't capture "the owner stops posting in week 3," which is the most common way these fail. Most real new stores make far less than these medians. These numbers are a plan, not a promise.

## Median journey for D (6 months)
7,142 visitors → 1,391 take the quiz and join the email list → 2,851 email opens → 115 email clicks → 181 buyers → 119 get past Google's warning → 50 still using it at 30 days → 28 refunds.
