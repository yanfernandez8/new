# T1D Pro welcome sequence — DRAFTS (owner "yes" required before turning on)
Trigger: customer joins with tag `relief-check` (from the quiz). Send with Shopify Email / Shopify Flow, or by hand at first.
Voice: the owner — young T1D, plain words, big-brother tone, no lecture, no medical advice.
Personalize with quiz tags: `pain-supplies`, `pain-forget`, `pain-cost`, `pain-insurance`, `pain-new`, `pain-kid`, `pain-travel`, `pain-carbs`; `ins-*`; `who-*`.
Footer on every email: *Not medical advice. We help with the money, paperwork and organizing side of diabetes. For anything about your health, talk to your care team. Unsubscribe anytime.*

---

## Email 1 — Day 0 (right away)
**Subject:** Your Diabetes Relief plan 💙
**Preview:** Plus why I built this.

Hey {{first_name | default: "there"}},

Thanks for taking the Relief Check. Your plan is below so you don't lose it.

**[Your plan: the free fixes for the problems you picked → link back to the quiz results / free guides]**

Quick intro: I've had type 1 since I was 16, and I learned almost all of the money and paperwork side on my own. I made the expensive mistakes so you don't have to.

Here's what being a T1D Pro gets you (free):
- Real answers. Reply to any of these emails with your problem and I'll read it myself.
- A Savings Drop once a month: price changes, new $35 programs, deadlines that matter.
- Free tools: a supply tracker and an insurance cost calculator.

Talk soon,
[Owner first name or "The Relief team"]

P.S. One thing to do today: hit reply and tell me the ONE diabetes thing stressing you out most. I answer every one.

---

## Email 2 — Day 1: your one quick win (send the version that matches their first pain tag)
**Subject:** One thing you can fix in 10 minutes

- **pain-cost:** "If you're on Lilly, Novo Nordisk or Sanofi insulin with commercial insurance or no insurance, look up that maker's $35/month program today (search 'Lilly Insulin Value Program', 'NovoCare MyInsulinRx' or 'Insulins Valyou'). I did this for my two Novo insulins and saved about $15 a month in 10 minutes. On Medicare? You're already capped at $35/month. If you pay more, call your plan."
- **pain-supplies:** "Count your UNOPENED sensors/pods/pens (not the one you're wearing) and ask your pharmacy how long delivery takes. If days left is less than delivery days + 7, order today. Want this done for you? That's what the free Lite tracker does → [link]"
- **pain-forget:** "Set one repeating phone alarm for each insulin time, named something you can't ignore. Then ask your care team whether a smart pen could help. Some log every dose for you."
- **pain-insurance:** "Next time something gets denied, say these words: 'Can you send me that denial in writing, with the policy you used?' Then reply to this email. I'll send you the letter template."
- **pain-new:** "Breathe. You don't have to learn everything this week. Today, just do one thing: write down every supply you use and where you get it. That list is the start of everything else."
- **pain-kid:** "Make one shared note with every supply and its expiration date (glucagon expires!), and give the school their own kit. The free tracker can send alerts to both parents → [link]"
- **pain-travel:** "Pack twice what you think you need (that's the ADA's tip) and keep it in your carry-on. The tracker counts exactly what to pack → [link]"
- **pain-carbs:** "Honest answer: carb math belongs to you and your care team, and I won't pretend otherwise. But free apps like CalorieKing can look carbs up for you, and some newer pumps use simpler meal announcements. Worth asking your care team about."

End every version with: "Did that help? Hit reply and tell me."

---

## Email 3 — Day 3: my story
**Subject:** I paid $170 a week because nobody told me

Hey {{first_name}},

Real talk for a second.

I was diagnosed with type 1 at 16. My mom raised me on her own, and nobody around me knew how insurance or pharmacy stuff worked. So I figured it out the hard way.

As a young adult, I picked the most expensive insurance plan I could find: $170 a week. I was scared I couldn't afford insulin otherwise.

Then I found out my state already caps insulin at $25 a month. Nobody told me. That's thousands of dollars a year I didn't have to spend.

That's why this exists. Not the medical side; that's you and your doctor. The money and paperwork side, where nobody hands you a manual.

If you've got a "nobody told me" story too, reply and tell me. I read every one.

[Owner]

---

## Email 4 — Day 7: did it work?
**Subject:** Quick check-in
**Preview:** Did the fix work?

Hey {{first_name}},

A week ago you told me {{first pain, in plain words}} was making diabetes harder. Did the quick fix help?

Just reply with:
- **"Yes"**, and I'll send you the next step
- **"Not yet"**, and tell me what got in the way. I'll help you figure it out

No sales pitch here. I just want to know if it worked.

[Owner]

---

## Email 5 — Day 10: the matching offer (ONLY if it fits their tags; otherwise send a free tool)
**Subject:** Want me to just handle it?

- **pain-supplies / pain-forget / pain-kid / pain-travel →** T1D Autopilot ($14): "It tracks your supplies, warns you before you run out (timed to YOUR delivery), and puts reminders on your phone at YOUR times. Set it up once. [link]"
- **pain-cost / pain-insurance →** Savings Audit ($39, money back if we don't find savings): "Tell me what you use and how you pay, and I'll find the cheapest way to get each thing, plus the exact words to say when you call. [link]"
- **who-t2n or pain-carbs only →** no offer. Send the free insurance calculator instead.

End: "Either way, you're a T1D Pro. The Savings Drop comes once a month, and you can always reply to me."

---

## Monthly — Savings Drop (template)
**Subject:** 💙 Savings Drop: {{month}}
1. **Deadline that matters** (e.g. "Open enrollment ends Jan 15", "Re-enroll in your $35 insulin program in January")
2. **One price or program change** (with a "check the program's own site" note)
3. **One member question, answered** (anonymous, with permission)
4. **Savings Wall:** "A member saved $__/month by __" (with permission)
5. One tool or tip
