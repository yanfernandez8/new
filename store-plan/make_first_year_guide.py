"""Build 'First Adult Year with T1D' — free PDF guide for young type 1 diabetics.

Usage: python3 store-plan/make_first_year_guide.py <out.pdf>
No medical or dosing advice. Money, paperwork, rights, systems only.
"""
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle, PageBreak, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Sans", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-B", F + "DejaVuSans-Bold.ttf"))

BLUE, INK, SOFT, LINE = HexColor("#2A7DE1"), HexColor("#1D2B36"), HexColor("#EEF5FD"), HexColor("#C9DDF5")

H1 = ParagraphStyle("h1", fontName="Sans-B", fontSize=20, leading=25, textColor=INK, spaceAfter=6)
KICK = ParagraphStyle("k", fontName="Sans-B", fontSize=9, leading=12, textColor=BLUE, spaceBefore=12, spaceAfter=2)
H2 = ParagraphStyle("h2", fontName="Sans-B", fontSize=12.5, leading=16, textColor=BLUE, spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("b", fontName="Sans", fontSize=10.5, leading=15, textColor=INK, spaceAfter=6)
BUL = ParagraphStyle("bu", parent=BODY, leftIndent=14, bulletIndent=2, spaceAfter=3)
BOX = ParagraphStyle("box", parent=BODY, spaceAfter=3)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=8.5, leading=11.5, textColor=HexColor("#5A6B78"))


def p(t, s=BODY): return Paragraph(t, s)
def bullets(items): return [Paragraph(i, BUL, bulletText="•") for i in items]


def box(title, lines, bg=SOFT):
    rows = [[p(f"<b>{title}</b>", BOX)]] + [[p(l, BOX)] for l in lines]
    t = Table(rows, colWidths=[6.5 * inch])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 1, LINE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                           ("TOPPADDING", (0, 0), (0, 0), 10), ("BOTTOMPADDING", (0, -1), (-1, -1), 10)]))
    return KeepTogether([Spacer(1, 4), t, Spacer(1, 8)])


def checklist(items):
    rows = [[p("☐", BOX), p(i, BOX)] for i in items]
    t = Table(rows, colWidths=[0.35 * inch, 6.15 * inch])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


def section(n, title):
    return [p(f"PART {n}", KICK), p(title, H1)]


def on_page(c, doc):
    c.saveState()
    c.setFillColor(BLUE); c.rect(0, letter[1] - 8, letter[0], 8, fill=1, stroke=0)
    c.setFont("Sans", 8); c.setFillColor(HexColor("#7A8A96"))
    c.drawString(inch, 0.55 * inch, "First Adult Year with T1D  ·  Not medical, legal or tax advice. Check details with your plan, doctor, or HR.")
    c.drawRightString(letter[0] - inch, 0.55 * inch, str(doc.page))
    c.restoreState()


def cover(c, doc):
    W, Hh = letter
    c.saveState()
    c.setFillColor(INK); c.rect(0, 0, W, Hh, fill=1, stroke=0)
    c.setFillColor(BLUE); c.rect(0, Hh * 0.42, W, 10, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Sans-B", 13); c.drawString(inch, Hh - 1.4 * inch, "FREE GUIDE")
    c.setFont("Sans-B", 40)
    c.drawString(inch, Hh - 2.4 * inch, "First Adult Year")
    c.drawString(inch, Hh - 3.05 * inch, "with T1D")
    c.setFont("Sans", 14); c.setFillColor(HexColor("#BFD7F5"))
    for i, line in enumerate(["The money, insurance and paperwork side of type 1",
                              "that nobody sat you down and explained.",
                              "", "For anyone 16–26 figuring it out on their own."]):
        c.drawString(inch, Hh - 3.9 * inch - i * 22, line)
    c.setFillColor(white); c.setFont("Sans", 11)
    c.drawString(inch, 1.6 * inch, "Written by someone diagnosed at 16 who learned all of this the expensive way.")
    c.setFillColor(HexColor("#7FA7D6")); c.setFont("Sans", 9)
    c.drawString(inch, 1.2 * inch, "Not medical advice. Nothing here tells you how to dose, eat or treat. That stays between you and your care team.")
    c.restoreState()


def story():
    s = []
    s += [PageBreak()]
    s += [p("Start here", H1),
          p("I was diagnosed with type 1 at 16. My mom raised me on her own, and nobody in my life knew how "
            "insurance, deductibles or pharmacy programs worked. So I learned by getting it wrong: I picked a "
            "pricey insurance plan because I thought I needed the \"best\" one for my meds, and I paid "
            "full price for things that had cheaper versions."),
          p("This guide is the stuff I wish someone had handed me. It is <b>not</b> about blood sugar, dosing or "
            "food. That is your care team's job. This is about everything around it: paying for it, keeping "
            "supplies stocked, your rights, and what to do when you age off a parent's plan."),
          box("How to use this guide", [
              "1. Skim the headings. Read the part that matches what's stressing you right now.",
              "2. Do the checklist on the last page, one box a week. That's it.",
              "3. Stuck? Take the free 60-second Diabetes Relief Check (link at the end) or write us your problem."])]

    # PART 1 insurance at 26
    s += [PageBreak()] + section(1, "Insurance when you're young")
    s += [p("Staying on a parent's plan", H2),
          p("Under US law, a parent's health plan that covers dependents has to let you stay on it until you turn 26, "
            "even if you're married, working, in school or living somewhere else. When coverage actually stops "
            "(your birthday, the end of that month, or the end of the year) depends on the plan, so ask."),
          p("Turning 26 (or losing coverage another way)", H2),
          p("Losing health coverage opens a <b>Special Enrollment Period</b>: usually 60 days to pick a new plan on "
            "HealthCare.gov or your state's marketplace, or through a job. You can often apply before the old "
            "coverage ends so there's no gap. A gap in coverage with T1D gets expensive fast, so mark this date."),
          box("Do this now", [
              "• Write down the exact date your current coverage ends.",
              "• 60 days before it, compare: your job's plans vs. the marketplace. Income matters: marketplace "
              "plans can come with tax credits that lower the monthly price.",
              "• Before you switch, check that your insulin, CGM/pump supplies and endo are covered on the new plan."]),
          p("The \"best plan\" trap", H2),
          p("The most expensive plan isn't automatically the cheapest for you. Many states cap what you pay for "
            "insulin each month (often $25–$35). Medicare caps insulin at $35 a month. <b>The catch:</b> state caps only "
            "apply to plans the state regulates. Many big employers \"self-fund\" their plans, and those usually "
            "don't have to follow state caps. Ask HR one question: <i>\"Is our plan fully insured or self-funded?\"</i>"),
          p("Then add it up for a full year: premiums (what comes out of every paycheck) + what you'd pay for "
            "your supplies and visits. The cheapest total wins, not the fanciest name. Our free Insurance "
            "Calculator does this math for you.")]

    # PART 2 words
    s += [PageBreak()] + section(2, "Insurance words in plain English")
    words = [("Premium", "What you pay every month (or paycheck) just to have the plan. You pay it even if you never use it."),
             ("Deductible", "What you pay yourself each year before the plan starts paying its share. Resets every year, usually Jan 1."),
             ("Copay", "A flat amount you pay for something, like $30 per visit or $25 per prescription."),
             ("Coinsurance", "A percent you pay after the deductible, like 20% of the bill."),
             ("Out-of-pocket max", "The most you'll pay in a year for covered care. After you hit it, the plan pays 100% of covered stuff for the rest of that year."),
             ("Formulary", "The plan's list of covered drugs and supplies. If your brand isn't on it, it costs more or needs paperwork."),
             ("Prior authorization", "The plan wants your doctor to explain why you need something before it pays. Common for CGMs and pumps."),
             ("In-network", "Doctors and pharmacies that have a deal with your plan. Out-of-network usually costs way more."),
             ("EOB", "Explanation of Benefits. A statement that shows what was billed and what you owe. It's not a bill, but check it against your bills."),
             ("HSA / FSA", "Accounts that let you pay medical costs with money that isn't taxed. HSAs only come with certain high-deductible plans.")]
    rows = [[p(f"<b>{w}</b>", BOX), p(d, BOX)] for w, d in words]
    t = Table(rows, colWidths=[1.6 * inch, 4.9 * inch])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("ROWBACKGROUNDS", (0, 0), (-1, -1), [SOFT, white]),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8)]))
    s += [t]

    # PART 3 supplies
    s += [PageBreak()] + section(3, "A supply system that doesn't run out")
    s += [p("Running out is rarely about money alone. It's usually about timing: the refill wasn't ready, the "
            "prior auth expired, or the mail order took a week. A system beats memory."),
          p("The 4 rules", H2)]
    s += bullets([
        "<b>Count only unopened supplies.</b> Never count the pen, vial, sensor or pod you're using right now. "
        "That's the most common reason people think they have more than they do.",
        "<b>Reorder by delivery time, not by feel.</b> If mail order takes 7 days, reorder when you have about two "
        "weeks left, not when you're on your last box.",
        "<b>Write down when you ordered.</b> Then check that it actually arrived. Orders get lost.",
        "<b>Know your expiry dates.</b> Especially backup supplies and glucagon, which sit unused for months."])
    s += [p("Ask your pharmacy or plan", H2)]
    s += bullets([
        "Can I get a <b>90-day supply</b> instead of 30? Fewer trips, fewer chances to run out.",
        "Can you turn on <b>auto-refill</b> and text me when it's ready?",
        "When does my <b>prior authorization</b> expire? Put that date in your calendar a month early."])
    s += [box("Make it automatic", ["Our T1D Autopilot sheet tracks your counts, tells you the day to reorder based on each "
                                    "item's delivery time, and pops up phone reminders. Optional. A notebook and phone "
                                    "calendar work too. The point is having a system."])]

    # PART 4 paying less
    s += [PageBreak()] + section(4, "Paying less for the same stuff")
    s += bullets([
        "<b>Insulin maker programs.</b> The big insulin makers (Lilly, Novo Nordisk, Sanofi) each run programs that "
        "can cap insulin around $35 a month for many people, insured or not. Rules change, so check the current terms "
        "on their sites. Heads-up: cash programs may not count toward your deductible.",
        "<b>GetInsulin.org</b> (from Beyond Type 1). Answer a few questions and it shows the programs you may qualify for.",
        "<b>Store-brand pen needles and supplies.</b> Many are the same sizes as name brands for less. Check the size "
        "(length and gauge) matches what your doctor prescribed, and ask them before switching.",
        "<b>Compare cash prices.</b> Sometimes a discount card or cash price beats your insurance copay for an item. "
        "Ask the pharmacist to run both.",
        "<b>HSA / FSA.</b> If your job offers one, paying with pre-tax money is like a discount on everything diabetes costs.",
        "<b>Year-end timing.</b> If you've already hit your deductible or out-of-pocket max, ask your pharmacy if you "
        "can fill before Jan 1, when it resets. Plans have refill-timing rules, so ask, don't assume.",
        "<b>Manufacturer CGM/pump support.</b> Device companies often have customer programs and coverage help lines. "
        "Call and ask what they offer."])
    s += [box("Real example", ["The person who wrote this was paying about $25 each for two Novo insulins. Using the "
                               "maker's $35 program for both together saved about $15 a month. Small, but it's every "
                               "month. Your numbers will be different. Check yours."])]

    # PART 5 adult endo + PART 6 rights
    s += [PageBreak()] + section(5, "Moving to an adult endo")
    s += bullets([
        "Ask your pediatric team <b>when</b> they stop seeing patients and who they'd recommend.",
        "Check the new endo is <b>in-network</b> before booking. New-patient waits can be months, so book early.",
        "Ask for a copy of your <b>records</b> and current prescriptions to bring.",
        "Make a short list: your devices, insulin types, pharmacy, and what you want help with. You're the one "
        "talking now, not your parent."])
    s += section(6, "Your rights at work and school")
    s += [p("In the US, diabetes counts as a disability under the <b>Americans with Disabilities Act</b> (for employers "
            "with 15+ workers). That means you can ask for <b>reasonable accommodations</b>, like breaks to check your "
            "levels or eat, keeping supplies and snacks at your station, or time off for appointments."),
          p("In K–12, a <b>Section 504 plan</b> covers this. In college, contact the <b>disability services office</b>. "
            "You don't have to tell everyone. You decide who knows."),
          box("Keep a paper trail", [
              "• Ask for accommodations in writing (email is fine) and save the replies.",
              "• Write down dates and what was said if there's a problem.",
              "• Free help: the American Diabetes Association's legal advocacy line, 1-800-DIABETES (1-800-342-2383)."])]

    # PART 7 emergency + budget
    s += [PageBreak()] + section(7, "Emergency basics")
    s += bullets([
        "Wear or carry a <b>medical ID</b> that says type 1 diabetes. Add it to your phone's lock-screen medical ID too.",
        "Check your <b>glucagon's expiry date</b>. Ask your doctor to show a roommate or partner how and when it's used.",
        "Keep an <b>emergency card</b> in your wallet: diagnosis, insulin types, emergency contacts, doctor's number.",
        "Pack extras when you travel, in your carry-on, plus a copy of your prescriptions."])
    s += section(8, "Budgeting for diabetes")
    s += [p("Diabetes is a fixed monthly cost, like rent. Treat it that way so it never surprises you.")]
    s += bullets([
        "Add up one year: premiums + supplies + visits. Divide by 12. That's your real monthly diabetes bill.",
        "Set that amount aside every month, even in cheap months, because January (deductible reset) hits hard.",
        "Build a small <b>diabetes emergency fund</b>, enough for one full month of supplies at full price, slowly over time.",
        "If debt is already a problem, call the hospital or clinic billing office and ask about payment plans or "
        "financial assistance. Many have programs, but they rarely offer them first."])

    # PART 9 people + checklist
    s += [PageBreak()] + section(9, "Your people")
    s += [p("Doing this alone is the hardest part. These are free and run by and for people with T1D:")]
    s += bullets(["<b>Beyond Type 1</b>: community, guides, and GetInsulin.org.",
                  "<b>Breakthrough T1D</b> (formerly JDRF): resources for every age, including young adults.",
                  "<b>College Diabetes Network</b>: chapters and guides for students and new grads."])
    s += [Spacer(1, 6), p("Your first-year checklist", H1), p("One box a week. Twelve weeks and you're set up better than most adults.")]
    s += [checklist([
        "Write down the date your current health coverage ends.",
        "Ask HR or your plan: fully insured or self-funded? Does my state's insulin cap apply?",
        "Add up last year: premiums + supplies + visits = my real yearly diabetes cost.",
        "Check GetInsulin.org and my insulin maker's program.",
        "Ask my pharmacy about 90-day fills and auto-refill.",
        "Put my prior authorization expiry dates in my calendar, a month early.",
        "Count my unopened supplies (not the one I'm using) and set reorder dates.",
        "Check expiry dates on glucagon and backup supplies.",
        "Set up a medical ID on my phone and carry an emergency card.",
        "Find an in-network adult endo (if I need one) and book early.",
        "Ask for any work or school accommodations I need, in writing.",
        "Set aside my monthly diabetes amount and start a small emergency fund."])]
    s += [Spacer(1, 10), box("Still stuck? Tell us your problem.", [
        "Take the free 60-second <b>Diabetes Relief Check</b> on our store. Pick what's stressing you and get a "
        "plan, or write your problem in your own words. A real person reads every message and writes back.",
        "No spam. No selling your info. Unsubscribe anytime."], bg=HexColor("#E3F0FF"))]
    s += [p("This guide is general information, not medical, legal, tax or insurance advice. Programs, prices and laws "
            "change; confirm details with your plan, pharmacy, HR or care team. Never change how you take insulin "
            "without talking to your doctor.", SMALL)]
    return s


def build(out):
    doc = BaseDocTemplate(out, pagesize=letter, leftMargin=inch, rightMargin=inch, topMargin=0.85 * inch,
                          bottomMargin=0.9 * inch, title="First Adult Year with T1D", author="T1D Autopilot")
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate("cover", [fr], onPage=cover), PageTemplate("body", [fr], onPage=on_page)])
    from reportlab.platypus import NextPageTemplate
    doc.build([NextPageTemplate("body")] + story())


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "First-Adult-Year-with-T1D.pdf")
