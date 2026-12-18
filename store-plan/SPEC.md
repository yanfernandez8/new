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
