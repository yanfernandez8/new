"""Builds the Savings Challenge & Debt Payoff Pack PDF (US Letter)."""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
import sys
W, H = letter; M = 48
INK, ACC, SOFT, LINE = HexColor("#1d2433"), HexColor("#2f9e6e"), HexColor("#e8f5ee"), HexColor("#c9d1cc")
out = sys.argv[1] if len(sys.argv) > 1 else "pack.pdf"
c = canvas.Canvas(out, pagesize=letter); c.setTitle("Savings Challenge & Debt Payoff Pack")
pg = [0]
def header(t, s):
    pg[0] += 1
    c.setFillColor(ACC); c.rect(0, H-70, W, 70, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("Helvetica-Bold", 22); c.drawString(M, H-45, t)
    c.setFont("Helvetica", 10); c.drawString(M, H-62, s)
    c.setFillColor(INK); c.setFont("Helvetica", 8); c.drawRightString(W-M, 24, f"Savings Challenge & Debt Payoff Pack  ·  {pg[0]}")
def grid(nums, cols, top, cell_h, label=lambda n: f"${n}"):
    cw = (W-2*M)/cols
    for i, n in enumerate(nums):
        x, y = M+(i%cols)*cw, top-(i//cols)*cell_h
        c.setStrokeColor(LINE); c.setFillColor(white); c.roundRect(x+3, y-cell_h+3, cw-6, cell_h-6, 5, stroke=1, fill=0)
        c.setFillColor(INK); c.setFont("Helvetica-Bold", 10 if cell_h > 30 else 9); c.drawCentredString(x+cw/2, y-cell_h/2-3, label(n))
def total_line(y, text): c.setFont("Helvetica-Bold", 12); c.setFillColor(INK); c.drawString(M, y, text)

# Cover
c.setFillColor(INK); c.rect(0,0,W,H,fill=1,stroke=0); c.setFillColor(ACC); c.rect(0,H*0.42,W,6,fill=1,stroke=0)
c.setFillColor(white); c.setFont("Helvetica-Bold", 40)
for i,t in enumerate(["Savings Challenge", "& Debt Payoff", "Pack"]): c.drawString(M, H*0.65-i*48, t)
c.setFont("Helvetica", 13); c.setFillColor(HexColor("#a8e6c8"))
c.drawString(M, H*0.36, "6 printable trackers · color in as you go · watch the debt disappear")
c.showPage()

# 100 envelope
header("100 Envelope Challenge", "Pick a random number each day, save that amount, cross it off. Total: $5,050")
grid(range(1,101), 10, H-95, 58); total_line(60, "Started: __________    Finished: __________    Saved: $ __________"); c.showPage()

# 52 week
header("52-Week Savings Challenge", "Week 1 save $1, week 2 save $2 ... week 52 save $52. Total: $1,378")
grid(range(1,53), 4, H-95, 46, label=lambda n: f"Week {n}  ·  ${n}"); total_line(48, "Running total: $ __________"); c.showPage()

# No-spend
header("30-Day No-Spend Challenge", "Only essentials (rent, bills, groceries). Color a day for every no-spend day.")
grid(range(1,31), 6, H-95, 90, label=lambda n: f"Day {n}")
c.setFont("Helvetica-Bold", 11); c.drawString(M, H-560, "Allowed (essentials):"); c.drawString(W/2, H-560, "Not allowed:")
c.setStrokeColor(LINE)
for i in range(5): c.line(M, H-585-i*22, W/2-20, H-585-i*22); c.line(W/2, H-585-i*22, W-M, H-585-i*22)
total_line(48, "Money NOT spent this month: $ __________"); c.showPage()

# Debt snowball
header("Debt Snowball Worksheet", "List debts smallest to largest. Pay minimums on all, throw every extra $ at the top one.")
cols = ["#", "Debt name", "Balance $", "Min payment $", "Interest %", "Paid off date"]; ws = [30, 170, 80, 90, 70, W-2*M-440]
y = H-100; c.setFillColor(SOFT); c.rect(M, y-22, sum(ws), 22, fill=1, stroke=0)
c.setFillColor(INK); c.setFont("Helvetica-Bold", 9); x = M
for col, w in zip(cols, ws): c.drawString(x+4, y-15, col); x += w
c.setStrokeColor(LINE)
for r in range(11): c.line(M, y-22-r*26, M+sum(ws), y-22-r*26)
x = M
for w in ws+[0]: c.line(x, y, x, y-22-10*26); x += w
c.setFont("Helvetica", 10)
for r in range(10): c.drawString(M+10, y-40-r*26, str(r+1))
total_line(H-430, "Total debt today: $ __________      Extra $ I can add each month: $ __________")
total_line(H-460, "Debt-free target date: __________")
c.showPage()

# Thermometer
header("Debt Payoff Thermometer", "Color in every 5% you pay off. Write the dollar amounts on the side.")
for k, cx in enumerate([W*0.3, W*0.7]):
    c.setStrokeColor(INK); c.setLineWidth(2); top, bot, tw = H-130, 170, 60
    c.roundRect(cx-tw/2, bot, tw, top-bot, 30, stroke=1, fill=0); c.circle(cx, bot-10, 45, stroke=1, fill=0)
    c.setLineWidth(0.8)
    for i in range(1, 20):
        yy = bot + i*(top-bot)/20; c.line(cx-tw/2, yy, cx-tw/2+18, yy)
        c.setFont("Helvetica", 8); c.drawString(cx+tw/2+6, yy-3, f"{i*5}%  $______")
    c.setFont("Helvetica-Bold", 11); c.drawCentredString(cx, 80, "Debt: ____________________")
c.showPage()

# Emergency fund
header("Emergency Fund Tracker", "Goal: 1 month of expenses first, then 3. Color a box for every $25 saved.")
total_line(H-100, "My goal: $ __________   (1 month of bills = $ __________ )")
grid(range(25, 25*81, 25), 10, H-120, 52); c.showPage()
c.save(); print(out, pg[0]+1, "pages")
