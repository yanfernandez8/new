# Spec: Digital printables store — v1

## Goal
First $100 in sales within 90 days, from a $10 start, with zero time on camera and ~15 min/week of owner time.

## Success measures
- Week 2: 3 products live, 1 sale or 200 store visits.
- Day 30: $50 revenue. Day 90: $100+ revenue.
- If Day 30 has < 100 visits → the problem is traffic, change content. If visits but no sales → the problem is the listing/price, test a new image or price.

## Scope (v1)
- 3 digital products (planner $12, savings pack $7, bundle $15).
- Delivery: Shopify Digital Products app (automatic email on purchase).
- Traffic: 5 Pinterest pins/week + 3 faceless short videos/week.

## Out of scope (v1)
- Paid ads (until $100 earned).
- Physical/print-on-demand products (revisit after first sales).
- Etsy cross-listing (revisit at Day 30).

## Weekly loop (what Claude does)
1. `/weekly-content` — researcher checks trends → content-writer drafts 5 pins + 3 video scripts → main session reviews → owner approves.
2. `/sales-check` — read orders/visits from Shopify (read-only), compare to targets, write 3-line summary + one recommended change to LOG.md.
3. Owner approves any publish/post.

## Gates
Every external write needs owner "yes" in chat (see CLAUDE.md Rules). Enforced in `.claude/settings.json` as "ask" permissions.

---

# Spec: T1D Autopilot — v1 (approved by owner 2026-12-19)

## The problem
Diabetes care is ~95% admin that falls on the patient: remembering insulin, reordering sensors/pods/insulin before running out, fighting insurance, finding the $35 insulin programs, keeping up with check-ups. Devices (pumps, CGMs) automate the *medical* part. Nobody automates the *admin* part for the patient. The owner is a T1D and has these exact problems (forgets doses, hates carb counting, can't find pricing info).

## The product
**T1D Autopilot** — a Google Sheet the buyer copies once. After a 5-minute setup it runs inside *their own* free Google account and sends phone notifications (Google Calendar) + emails. No app to install, no monthly fee, no health data ever leaves their account (a selling point).

## Who it's for (segments)
| Segment | Their pain | What Autopilot does for them |
|---|---|---|
| **Newly diagnosed (adult T1D/LADA, or type 2 just started on insulin)** | Overwhelmed; doesn't know what supplies to order, how insurance works, what check-ups are normal | "First 90 Days" setup: supply starter checklist, auto care calendar (endo visits, yearly eye/foot/dental reminders per ADA general guidance), questions-for-my-doctor log, savings finder on day 1 |
| **Long-time T1D (owner's segment)** | Burnout, forgetting doses, running out of sensors on a Friday night, insurance denials | Dose reminders, supply run-out alerts 10/7/3 days out, insurance letter templates, travel packing calculator |
| **Parents / caregivers of T1D kids** | Tracking supplies at home + school nurse, 504 dates, expiring glucagon | Alerts go to multiple emails (both parents, sitter); tracks supplies by location (home/school/bag) + expiration dates |
| **Type 2 on insulin (biggest market)** | Cost, refills, remembering | Savings finder, refill alerts, dose reminders |

## Modules (v1)
1. **Supply Autopilot** — enter item, amount on hand, how fast you use it, refill source. Calculates run-out date; emails + calendar alerts 10/7/3 days before. Also tracks expiration dates (insulin, glucagon, strips).
2. **Routine Reminders** — the buyer types their own times (insulin, sensor/site change days). Creates recurring Google Calendar events with phone pop-ups. We never suggest doses or times.
3. **Insulin & Supply Savings Finder** — answers 3 questions (insurance type, insulin brand, state) → shows matching manufacturer $35 programs, Medicare cap, state caps, GetInsulin.org. Dated "last checked" + "verify" note.
4. **Insurance Toolkit** — fill-in letters auto-filled from the profile tab: refill-too-soon override request, prior authorization request to the doctor's office, appeal of a denial, formulary exception request.
5. **Care Calendar** — recurring check-up reminders (buyer sets the interval).
6. **Travel Mode** — enter trip length → packing list with counts calculated from their usage rate.
7. **Emergency Card** — printable wallet card with their emergency contacts and "I have type 1 diabetes" info. No dosing.

## Guardrails (non-negotiable)
- No dosing, carb ratios, correction math, or glucose interpretation. Ever. (That's an FDA-regulated medical device.)
- Disclaimer in sheet + listing: "Organization tool, not medical advice. Follow your care team."
- Pricing info is dated and says to verify.
- No CGM/health data integration in v1. Data stays in the buyer's Google account.

## Pricing (assumptions, not promises)
- **Free:** Insulin Savings Finder (lead magnet → email list).
- **$19 one-time** (launch price $14): full Autopilot sheet + setup guide PDF.
- **Later, only if 50+ sales:** $4.99/mo hosted app with SMS — paid for with earned money.
- Math: 2% of visitors buy (typical digital range 1–3%) → 1,000 visitors ≈ 20 sales ≈ $280–380. Traffic is the variable.

## Reach plan (faceless)
- **TikTok/Reels:** "Things I automated as a type 1 diabetic" screen-recording series; AI voice or text-only. Owner's real story = the hook.
- **Pinterest:** targets parents of T1D kids (heavy Pinterest users) — "T1D school supply checklist", "never run out of Dexcom sensors".
- **Store blog / SEO:** "How to get insulin for $35 in 2027", "When to reorder Dexcom/Omnipod supplies", "Newly diagnosed type 1 checklist".
- **Communities:** T1D Reddit + Facebook parent groups — owner participates honestly as a T1D and shares the *free* finder only; follow each group's self-promo rules.
- **Email:** free finder → 3-email welcome sequence → Autopilot offer.
- **Later:** 30% affiliate for T1D creators; November = Diabetes Awareness Month push.

## Build plan
1. Build sheet + Apps Script in repo (`t1d-autopilot/`): tabs Setup, Supplies, Reminders, Care Calendar, Savings, Letters, Travel, Emergency Card; menu "T1D Autopilot → Turn on alerts".
2. Owner installs it in their own Google account and uses it 7 days (dogfood).
3. Fix issues → setup guide PDF (screenshots, explains Google's "unverified app" warning) → mockups → Shopify draft at $19.
4. Free Savings Finder page/PDF for the email list.
5. Owner says "publish" → live.

## Success measures
- Dogfood: 7 days, zero missed alerts, owner says it actually helped.
- Day 30 after launch: 100 free finder signups, 5 paid sales, refund rate < 10%.

## Known risks
- Google shows an "unverified app" warning when the buyer turns on the script → setup guide must walk them through it calmly; some buyers will drop off here.
- Savings programs change → re-check monthly (add to `/sales-check`).
- Health topic → stricter ad rules on Meta/TikTok for paid ads (organic first anyway).

## Update 2026-12-19 (after simulation)
- **Alerts are timed from delivery:** each supply has "Delivery takes (days)". There is a "Reorder this week" heads-up at delivery+7 days, a daily "ORDER TODAY" at delivery+2 until "Ordered on" is filled in, a "did it arrive?" check every 3 days after, and OUT daily. Setup setting = extra warning days (default 7).
- **"Unopened on hand" excludes the unit in use** (the sim showed counting it is worse than no tool).
- **Front door = "Diabetes Relief Check" quiz** (owner idea): "What's your #1 diabetes headache?" (running out of supplies / remembering insulin / cost / insurance fights / just diagnosed / my kid has T1D / travel) → type (T1, T2 on insulin, parent) → insurance type → email → a personalized email plan pointing to the matching free fix + Autopilot. Admin and life problems only; medical questions → "ask your care team". Collect the minimum data; privacy note on the form.
- **Fix the biggest leak next:** a setup video plus a no-script "Lite" mode (formulas + calendar file, no Google warning).
- Results: `store-plan/funnel-sim-results.md`.

---

# Spec: "Diabetes Partner" services (proposed 2026-12-19, owner idea — NOT approved to build yet)

## Problem
Auto-refill exists at pharmacies and supply companies, but it fails silently (refills run out, prior auths expire, insurance resets in January, formulary changes). Prices vary a lot by route (insurance vs maker $35 program/copay card vs cash discount vs 90-day vs mail-order), and nobody compares them.

## What we can't do
Buy, resell, or place orders for Rx supplies (pharmacy/DME licenses). Change prescriptions. Give medical advice.

## Offers
1. **Savings Audit, ~$39 one-time, refund if we find no savings.** Customer fills an intake (supplies, brands, insurance type, pharmacy/supplier, current monthly cost). Claude researches every route; owner reviews; customer gets a 1-page "cheapest way to get each item" plan plus call scripts. **First thing to test: 5 audits by hand.**
2. **Diabetes Partner, ~$15/mo (after audits prove demand).** We set up auto-refills with them, track refills remaining, prior-auth expiry and insurance changes, price-check each refill, draft insurance letters, and send a January reset checklist. We contact pharmacies/insurers only with a signed authorization form from the customer.
3. Autopilot Pro add-on: a "refill request" button that writes a ready email/letter to their pharmacy (customer sends).

## Guardrails
- Written authorization before contacting anyone for a customer. Minimum data, stored securely, never sold. No medical advice — "ask your doctor" only.
- Before charging for #2: check patient-advocate rules (state) and privacy duties (FTC Health Breach Notification Rule) with a lawyer.
- Every customer-facing email goes out only after owner approval (CLAUDE.md gate).

## Success measures
- 5 paid audits; at least 3 find savings > $39; at least 2 say they'd pay monthly.

---

# Spec: Diabetes Insurance Cost Calculator (free tool, 2026-12-19)
Why: the owner (T1D, job plan) paid $170/week in premiums for the "best" plan, not knowing his state's insulin cap ($25/30 days, Texas, state-regulated plans) already covered insulin. Many diabetics overpay on premiums out of fear.
What: a Google Sheet comparing up to 3 plans. True yearly cost = premiums + insulin (state cap or plan copay) + CGM/needles through deductible and coinsurance + visits, capped at the out-of-pocket max. Highlights the cheapest plan. Every estimate is labeled. Not insurance advice. Checklist: state-regulated vs self-funded, endo in network, Dexcom and insulin on formulary.
Use: free lead magnet + the core of the Savings Audit. Owner's case = first example.

---

# Spec: T1D Pro membership + customer experience (owner idea, 2026-12-19)
Inspired by the owner's workplace Pro program: same prices for everyone, but Pros feel known, helped, and welcomed. Translate the *treatment*, not discounts.

## Tiers
- **T1D Pro (free, join via quiz):** free tools (Lite sheet, insurance calculator, savings guide); "Ask a T1D" personal answer within 48h; monthly Savings Drop email (price/program changes, deadlines); diaversary note.
- **Autopilot ($14) / Savings Audit ($39, money-back):** one-time.
- **Pro+ = Diabetes Partner (~$29/mo, raised from $15 per business model):** refill and prior-auth watch, price checks, insurance letters, open-enrollment plan review. Needs lawyer/state check first.

## Service standards ("the smile")
First win in 10 minutes. Reply within 24h, by name, plain words, no judgment. Day-7 "did it work?" follow-up. Never sell to someone it won't help. Celebrate wins (with permission) on a Savings Wall. Bring-a-buddy: a member gives a friend a free audit.

## Journey
Day 0 quiz plan + welcome email → Day 1 quick win → Day 3 founder story → Day 7 "did it work?" → Day 10 matching offer (only if it fits their tags) → monthly Savings Drop → diaversary.

## Traffic loop
Member questions → anonymized posts/pins/videos. Seasonal calendar (Dec refills, Jan insurance reset, Aug back-to-school/504, summer travel, Nov awareness month). Founder story as the anchor post.

## Measures
Quiz → join rate, Day-7 reply rate, "did it help" yes %, referrals per member, Pro → paid conversion.

## Gates
All emails/posts drafted by Claude, sent only after owner "yes". Community spaces (Facebook group/Discord) are created by the owner.

---

# Spec: "First Adult Year with T1D" guide (free PDF lead magnet, 2026-12-19, owner yes)
For: young T1Ds (~16–26) handling it alone (the owner's story). Plain words, big-brother tone. Sections: insurance at 26 + job vs marketplace + state cap; insurance words in plain English; a supply system that doesn't run out; paying less (maker $35 programs, GetInsulin.org, store-brand needles, HSA/FSA, year-end timing); moving to an adult endo; your rights at work and school + a paper trail; emergency basics; budgeting for diabetes; your people. Ends with a checklist and the Relief Check CTA. No medical advice. File: store-plan/make_first_year_guide.py → First-Adult-Year-with-T1D.pdf.

---

# Spec: T1D Home Base (interactive, replaces the long guide as the front door), 2026-12-19
Owner feedback: "nobody cares about a 9-page doc". Wants it interactive and warm ("feel at home"), and doing the work FOR people. Users should do almost nothing.
- **What:** one mobile page (self-contained HTML, Shopify page body). English/Spanish toggle (owner is Dominican; feel at home).
- **Story strip:** 6 tap-through cards with the owner's real story: DR → NY at 7, shelters, many schools, NY→MA, coma at 16 → T1D, overpaid $170/wk, built this. Faceless; no name.
- **4 taps, ~30 sec:** coverage situation; age (or the year they turn 26); what's hardest (up to 3); insulin maker.
- **"We did it for you" results.** Each card has ONE button:
  - Add reminders to phone (.ics: monthly supply check, prior-auth check, Dec deductible-reset reminder, plus "coverage ends" 60 days before 26 if on a parent's plan)
  - Copy HR message
  - Copy pharmacy script
  - Open insulin savings finder (GetInsulin.org)
  - Copy accommodation email
  - Community links
  - Big "Do it for me" handoff: email + optional note → store contact form with answers attached → a real person replies
- **Signup:** newsletter form tagged `home-base, lang-*, cov-*, age-*, pain-*`.
- **Rules:** no medical, dosing or food advice. Every template says to check with your plan, HR or care team. The full PDF guide stays as an optional "save it" download.
- **Test:** Playwright EN+ES flow, .ics validity, copy buttons, no JS errors, mobile screenshots.
- **File:** store-plan/home-base/t1d-home-base.html. Goes live only on owner yes.

---

# Spec: Company structure (agent org chart), 2026-12-20
Owner ask: "a head manager that thinks and makes decisions, then departments where someone thinks, someone reviews, and one executes."
- **Owner:** final yes on anything public or that costs money (unchanged gate).
- **Head Manager = main session (big model):**
  - Picks what to work on, writes the brief, approves plans, makes the final call.
  - The ONLY one that touches Shopify, email, social or Drive, and the only one that talks to the owner.
- **Departments:** Growth (traffic and content), Product (pages, sheets, tools), Care (customer replies and emails). Each has 3 roles:
  - **Thinker** (sonnet, read and research only): turns the brief into a plan with options and a recommendation.
  - **Doer** (haiku for writing, sonnet for building): makes the thing from the approved plan. Writes files only in store-plan/ drafts or build folders.
  - **Checker** (sonnet, read-only plus tests or fact-check): returns PASS / FIX / BLOCK against the house rules.
- **Shared:** researcher (web facts).
- **Flow (`dept` skill):** Head brief → Thinker plan → Head approves → Doer makes → Checker reviews (max 2 fix loops) → Head decides → owner yes if public. Each decision is one line in store-plan/DECISIONS.md.
- **House rules every agent gets:**
  - no medical, dosing or food advice
  - no promised results; show numbers and assumptions
  - facts need a source
  - faceless, owner's privacy, never the owner's email
  - plain words, EN/ES where the customer sees it
  - nothing posts, sends or publishes without the owner.
