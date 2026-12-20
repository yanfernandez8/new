# Business memory — read this first every session

This repo runs a one-person digital-products business on Shopify. Claude does the work; the owner approves anything that goes public or costs money.

## The business (current state)
- **Store:** "My Store 2" on Shopify, US, USD, timezone America/New_York. Plan: **trial** — must pick a plan before checkout works.
- **Model:** faceless digital printables. No inventory, no shipping, ~95% margin.
- **Budget:** started with $10. Don't spend money that hasn't been earned yet.
- **Owner preferences:** does NOT want to appear on camera. Wants things automated. Talks casually and fast — keep replies short, plain, and action-first.

## Products (files in `store-plan/`)
| Product | Price | File | Status |
|---|---|---|---|
| 90-Day Side Hustle & Budget Planner | $12 | 90-Day-Side-Hustle-Budget-Planner.pdf | DRAFT in Shopify (gid://shopify/Product/15605596946590), photo added, no file attached |
| Savings Challenge & Debt Payoff Pack | $7 | Savings-Challenge-Debt-Payoff-Pack.pdf | DRAFT in Shopify (gid://shopify/Product/15605597012126), photo added, no file attached |
| The Money Reset Bundle | $15 (compare $19) | Money-Reset-Bundle.pdf | DRAFT in Shopify (gid://shopify/Product/15605597044894), photo added, no file attached |
| **T1D Autopilot** (main bet) | $14 (compare $19) | t1d-autopilot/Code.gs (Google Sheet + Apps Script) | DRAFT in Shopify (gid://shopify/Product/15605633745054), photo added. Built + simulated (18/18 tests). Needs: owner's 5-min real Google install → template copy link + setup guide PDF |
| Our Story page (founder story) | — | store-plan/founder-story.md | UNPUBLISHED page (gid://shopify/Page/167694925982). Owner OK'd sharing story 2026-12-19 |
| Welcome email sequence (5 + monthly) | — | store-plan/emails/welcome-sequence.md | DRAFT text only. Not set up in Shopify Email yet; needs owner yes to turn on |
| **T1D Home Base** (new front door) | free | store-plan/home-base/t1d-home-base.html | NOT on Shopify yet. EN/ES, owner's story cards, 4 taps → done-for-you plan (phone reminders .ics, copy-paste HR/pharmacy/work scripts, "Do it for me" form). 42/42 Playwright checks. First Adult Year PDF = optional backup |
| Diabetes Relief Check quiz page | free (lead magnet) | store-plan/quiz/diabetes-relief-check.html | UNPUBLISHED page (gid://shopify/Page/167679328414). Tags signups by pain; "own words" box → store inbox → Claude drafts replies, owner sends |

Listing copy: `store-plan/listings.md`. Mockups: `store-plan/images/`. Rebuild PDFs with `python3 store-plan/make_planner.py <out>` / `make_savings_pack.py <out>`.

## Blockers (update when cleared)
- [ ] Shopify **Digital Products** app not installed — owner must click install. Products exist as drafts, but PDFs can't be delivered automatically until it's installed.
- [ ] Shopify plan: owner says picked (2026-12-19) but API still shows trial — verify.

## Traffic plan
Faceless only: Pinterest pins (main), faceless TikTok/Reels (screen recordings + AI voice), store blog posts for SEO. Scripts: `store-plan/faceless-video-scripts.md`.

## Rules (gates)
1. **Never publish, send, post, or spend without an explicit "yes" from the owner in the current conversation.** This covers: publishing products, theme changes, emails, social posts, paid video/voice generation, invoices, git push to anything but the working branch.
2. Products are created as **drafts**. Owner says "publish" → then publish.
3. Never guess Shopify IDs — look them up.
4. Don't claim something will make money. Show numbers and assumptions.
5. Before building anything new, write or update a spec in `store-plan/SPEC.md` first.

## Company structure (how work gets done)
- **Owner** says yes or no to anything public or that costs money.
- **Head Manager** (main session, big model) thinks, decides, briefs departments and reviews the final work. It is the ONLY one that touches Shopify, email, social or Drive, and the only one that talks to the owner.
- **Departments.** Each runs thinker → doer → checker:
  | Dept | Thinker | Doer | Checker |
  |---|---|---|---|
  | Growth (traffic, content) | growth-strategist | content-writer | growth-reviewer |
  | Product (pages, sheets, tools) | product-architect | product-builder | product-qa |
  | Care (customer replies, emails) | care-planner | care-writer | care-reviewer |
  Shared: `researcher` for web facts.
- Run a job with the `dept` skill (`.claude/skills/dept/SKILL.md`). Log decisions in `store-plan/DECISIONS.md`.
- Department agents never get write access to Shopify, email or social. They hand drafts back.

## Log
Append one line per session to `store-plan/LOG.md`: date, what changed, what's next.
