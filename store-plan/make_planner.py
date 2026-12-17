"""Builds the 90-Day Side Hustle & Budget Planner PDF (US Letter, printable + fillable by hand)."""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
import sys

W, H = letter
INK, ACC, SOFT, LINE = HexColor("#1d2433"), HexColor("#2f9e6e"), HexColor("#e8f5ee"), HexColor("#c9d1cc")
M = 48
out = sys.argv[1] if len(sys.argv) > 1 else "planner.pdf"
c = canvas.Canvas(out, pagesize=letter)
c.setTitle("90-Day Side Hustle & Budget Planner"); c.setAuthor("My Store 2")
page_no = [0]

def header(title, sub=None):
    page_no[0] += 1
    c.setFillColor(ACC); c.rect(0, H-70, W, 70, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("Helvetica-Bold", 22); c.drawString(M, H-45, title)
    if sub: c.setFont("Helvetica", 10); c.drawString(M, H-62, sub)
    c.setFillColor(INK); c.setFont("Helvetica", 8)
    c.drawRightString(W-M, 24, f"90-Day Side Hustle & Budget Planner  ·  {page_no[0]}")

def lines(y0, n, gap=22, x0=M, x1=W-M, label=None):
    c.setStrokeColor(LINE); c.setLineWidth(0.6)
    if label: c.setFont("Helvetica-Bold", 11); c.setFillColor(INK); c.drawString(x0, y0+8, label); y0 -= 14
    for i in range(n): c.line(x0, y0-i*gap, x1, y0-i*gap)
    return y0-n*gap

def table(y, cols, widths, rows, rh=20):
    x = M; c.setFillColor(SOFT); c.rect(M, y-rh, sum(widths), rh, fill=1, stroke=0)
    c.setFillColor(INK); c.setFont("Helvetica-Bold", 9)
    for col, w in zip(cols, widths): c.drawString(x+4, y-14, col); x += w
    c.setStrokeColor(LINE); c.setLineWidth(0.6)
    for r in range(rows+1): c.line(M, y-rh-r*rh, M+sum(widths), y-rh-r*rh)
    x = M
    for w in widths+[0]: c.line(x, y, x, y-rh-rows*rh); x += w
    return y-rh-rows*rh

def box(x, y, w, h, title):
    c.setStrokeColor(LINE); c.roundRect(x, y-h, w, h, 6, stroke=1, fill=0)
    c.setFillColor(ACC); c.setFont("Helvetica-Bold", 10); c.drawString(x+8, y-16, title)

# --- Cover
c.setFillColor(INK); c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(ACC); c.rect(0, H*0.42, W, 6, fill=1, stroke=0)
c.setFillColor(white); c.setFont("Helvetica-Bold", 44)
c.drawString(M, H*0.62, "90-Day"); c.drawString(M, H*0.62-52, "Side Hustle &"); c.drawString(M, H*0.62-104, "Budget Planner")
c.setFont("Helvetica", 14); c.setFillColor(HexColor("#a8e6c8"))
c.drawString(M, H*0.36, "Start with almost nothing. Track every dollar. Build income in 90 days.")
c.setFont("Helvetica", 10); c.setFillColor(white); c.drawString(M, 60, "Name: ________________________     Start date: ____________")
c.showPage()

# --- How to use
header("How to use this planner", "15 minutes a week is enough")
tips = ["1. Fill in your Money Snapshot today — be honest, nobody sees it but you.",
        "2. Pick ONE side hustle using the Idea Scorer. Don't start three.",
        "3. Set your 90-day goal: a number in dollars, not a feeling.",
        "4. Each week: plan 3 actions, log income & spending, rate the week.",
        "5. Every 30 days: do the Monthly Review and adjust.",
        "6. Rule of thumb: spend nothing on a hustle until it has earned something."]
c.setFont("Helvetica", 12); c.setFillColor(INK)
for i, t in enumerate(tips): c.drawString(M, H-120-i*30, t)
box(M, H-330, W-2*M, 120, "My why (what will this money change for me?)"); lines(H-370, 3, 24, M+10, W-M-10)
c.showPage()

# --- Money snapshot
header("Money Snapshot", "Where you are on Day 1")
y = table(H-100, ["Item", "Amount ($)", "Notes"], [220, 100, W-2*M-320],
          ["Cash / checking", "Savings", "Owed to me", "Credit card debt", "Other debt", "Monthly income", "Monthly must-pay bills", "Left over each month"].__len__())
items = ["Cash / checking", "Savings", "Owed to me", "Credit card debt", "Other debt", "Monthly income", "Monthly must-pay bills", "Left over each month"]
c.setFont("Helvetica", 10)
for i, t in enumerate(items): c.drawString(M+4, H-100-20-14-i*20, t)
box(M, y-30, W-2*M, 140, "My 90-day goal"); c.setFont("Helvetica", 11); c.setFillColor(INK)
c.drawString(M+12, y-70, "By ____________ I will have earned $ ________ from my side hustle")
c.drawString(M+12, y-100, "and saved $ ________ .  First milestone: $ ________ by day 30.")
c.showPage()

# --- Idea scorer
header("Side Hustle Idea Scorer", "Score 1–5 each. Pick the highest total.")
table(H-100, ["Idea", "Cheap (5=$0)", "Skills", "Demand", "Time fit", "Fun", "Total"],
      [176, 66, 66, 56, 56, 46, W-2*M-466], 10, rh=28)
starters = ["Digital printables", "Print-on-demand merch", "Reselling thrift finds", "Freelance (design, writing, editing)",
            "Lawn / cleaning / pet care", "Tutoring", "Faceless content page"]
box(M, H-440, W-2*M, 150, "Ideas that cost $0–$10 to start"); c.setFont("Helvetica", 10); c.setFillColor(INK)
for i, s in enumerate(starters): c.drawString(M+14 + (i%2)*250, H-470-(i//2)*20, "• " + s)
c.showPage()

# --- Monthly budget x3
for mth in range(1, 4):
    header(f"Month {mth} Budget", "Plan it before the month starts; compare at the end")
    cats = ["Income — job", "Income — side hustle", "Rent / housing", "Food", "Transport", "Phone / internet",
            "Subscriptions", "Debt payments", "Savings", "Hustle reinvestment", "Fun", "Other"]
    table(H-100, ["Category", "Planned $", "Actual $", "Difference"], [220, 100, 100, W-2*M-420], len(cats))
    c.setFont("Helvetica", 10)
    for i, t in enumerate(cats): c.drawString(M+4, H-134-i*20, t)
    box(M, H-400, W-2*M, 100, "One spending habit I'll cut this month"); lines(H-440, 2, 24, M+10, W-M-10)
    c.showPage()

# --- Weekly pages x13
for wk in range(1, 14):
    header(f"Week {wk}", "Date: ____________ to ____________")
    box(M, H-90, W-2*M, 110, "Top 3 actions this week"); 
    for i in range(3):
        c.setFont("Helvetica", 11); c.drawString(M+12, H-128-i*24, f"{i+1}.")
        c.setStrokeColor(INK); c.rect(M+30, H-130-i*24, 10, 10, stroke=1, fill=0)
        c.setStrokeColor(LINE); c.line(M+48, H-130-i*24, W-M-12, H-130-i*24)
    y = table(H-220, ["Day", "Hustle income $", "Spent $", "What I did"], [70, 100, 80, W-2*M-250], 7)
    c.setFont("Helvetica", 10)
    for i, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]): c.drawString(M+4, H-254-i*20, d)
    box(M, y-20, (W-2*M)/2-6, 150, "Wins"); lines(y-60, 4, 24, M+10, M+(W-2*M)/2-16)
    box(M+(W-2*M)/2+6, y-20, (W-2*M)/2-6, 150, "Fix next week"); lines(y-60, 4, 24, M+(W-2*M)/2+16, W-M-10)
    c.setFont("Helvetica-Bold", 11); c.setFillColor(INK)
    c.drawString(M, y-200, "Week total earned $ _______    Rate this week:  1   2   3   4   5")
    c.showPage()
    if wk % 4 == 0 and wk < 13:
        header(f"Day {wk//4*30} Review", "Check in with your goal")
        qs = ["Total earned so far:", "Total saved so far:", "What worked best?", "What wasted time or money?",
              "Am I on track for my 90-day goal? If not, what changes?", "Next 30 days, I will focus on:"]
        yy = H-110
        for q in qs: yy = lines(yy, 2, 24, label=q) - 18
        c.showPage()

# --- Final review
header("Day 90 Review", "Look how far you came")
yy = H-110
for q in ["Total earned in 90 days:", "Total saved / debt paid:", "Biggest lesson:", "Keep doing:", "Stop doing:", "My next 90-day goal:"]:
    yy = lines(yy, 2, 24, label=q) - 18
c.showPage(); c.save()
print(out, page_no[0]+1, "pages")
