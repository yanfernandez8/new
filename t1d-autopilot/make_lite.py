"""T1D Autopilot LITE — formulas only, no Apps Script, no Google warning.
Opens in Google Sheets and works instantly. Run: python3 t1d-autopilot/make_lite.py <out.xlsx>"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation

OUT = sys.argv[1] if len(sys.argv) > 1 else 'T1D-Autopilot-Lite.xlsx'
BLUE, INK, SOFT = '2A7DE1', '1D2B36', 'EEF5FD'
H = Font(bold=True, color='FFFFFF', size=11)
HF = PatternFill('solid', fgColor=BLUE)
INPUT = PatternFill('solid', fgColor='FFF9E6')
thin = Border(bottom=Side(style='thin', color='DFE7EF'))
wb = Workbook()

def head(ws, cols, widths):
    ws.append(cols)
    for i, w in enumerate(widths, 1):
        c = ws.cell(1, i); c.font = H; c.fill = HF; c.alignment = Alignment(wrap_text=True, vertical='center')
        ws.column_dimensions[c.column_letter].width = w
    ws.row_dimensions[1].height = 34
    ws.freeze_panes = 'A2'

def color_rules(ws, rng, col):
    red, ora, grn = PatternFill('solid', fgColor='F8D7D4'), PatternFill('solid', fgColor='FDEBC8'), PatternFill('solid', fgColor='D7F0E3')
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'OR(LEFT(${col}2,3)="OUT",LEFT(${col}2,5)="ORDER",LEFT(${col}2,7)="EXPIRED",LEFT(${col}2,7)="OVERDUE")'], fill=red, font=Font(bold=True, color='9B1C12')))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'OR(LEFT(${col}2,7)="Reorder",LEFT(${col}2,3)="Due",LEFT(${col}2,8)="Expiring",LEFT(${col}2,7)="Ordered")'], fill=ora))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'${col}2="OK"'], fill=grn))

# ---------------- Start Here ----------------
st = wb.active; st.title = 'Start Here'
st.column_dimensions['A'].width = 6; st.column_dimensions['B'].width = 110
st['B1'] = 'T1D Autopilot Lite — fill the yellow cells. Everything else updates itself every time you open this.'
st['B1'].font = Font(bold=True, size=14, color=INK)
steps = [
 'Supplies tab: one row per thing you use. "Unopened on hand" = units NOT opened yet. Never count the one you are wearing/using.',
 '"1 lasts (days)": Dexcom G7 = 10, Libre 3 = 14, Omnipod = 3, infusion set = 2-3, test strips at 4/day = 0.25. Insulin: how many days one vial/box lasts YOU.',
 '"Delivery takes (days)": how long your pharmacy or supply company usually takes.',
 'When you order: put the date in "Ordered on". When the box arrives: change "Unopened on hand" AND today\'s date in "Counted on", and clear "Ordered on".',
 'Red = act today. Orange = this week. Green = you\'re good. Check it once a week (Sunday works) — or add the phone reminder below.',
 'Phone reminder: in Google Calendar, make a repeating event "Check T1D Autopilot" every Sunday. Add your insulin times as repeating events too.',
 'Care Calendar: fill "Last done". Change "Every (months)" to what your doctor says.',
 'Want automatic emails before you run out (no checking needed)? That\'s T1D Autopilot Pro.',
 'Not medical advice. This only tracks supplies, dates and reminders you enter. Always follow your care team.',
]
for i, s in enumerate(steps, 3):
    st.cell(i, 1, i - 2).font = Font(bold=True, color=BLUE)
    st.cell(i, 2, s).alignment = Alignment(wrap_text=True)
    st.row_dimensions[i].height = 32

# ---------------- Settings ----------------
se = wb.create_sheet('Settings')
se.column_dimensions['A'].width = 48; se.column_dimensions['B'].width = 30
rows = [('Extra warning days (on top of delivery time)', 7), ('Your name', ''), ('Insurance type (Commercial / Medicare / Medicaid / None)', ''),
        ('Next trip length (days)', ''), ('Travel extra % (ADA suggests packing twice = 100)', 100),
        ('Emergency contact 1 (name + phone)', ''), ('Emergency contact 2 (name + phone)', ''), ('Doctor / clinic + phone', '')]
se.append(['Setting', 'Your answer']); se['A1'].font = H; se['A1'].fill = HF; se['B1'].font = H; se['B1'].fill = HF
for r in rows:
    se.append(list(r)); se.cell(se.max_row, 2).fill = INPUT
ins = DataValidation(type='list', formula1='"Commercial,Medicare,Medicaid,None,Not sure"', allow_blank=True); se.add_data_validation(ins); ins.add('B4')

# ---------------- Supplies ----------------
su = wb.create_sheet('Supplies')
head(su, ['Item', 'Where', 'Unopened on hand\n(NOT the one in use)', '1 lasts (days)', 'Counted on', 'Expires', 'Delivery takes (days)', 'Ordered on',
          'Runs out', 'Days left', 'STATUS'], [26, 11, 17, 11, 13, 13, 12, 13, 13, 10, 44])
ex = [('CGM sensors', 'Home', None, 10, None, None, 5), ('Pump pods / infusion sets', 'Home', None, 3, None, None, 5),
      ('Insulin (vials or pen boxes)', 'Home', None, None, None, None, 2), ('Pen needles / syringes', 'Home', None, None, None, None, 2),
      ('Test strips', 'Home', None, 0.25, None, None, 2), ('Glucagon', 'Bag', 1, None, None, None, 2)]
N = 30
for r in range(2, N + 2):
    vals = ex[r - 2] if r - 2 < len(ex) else (None,) * 7
    for c, v in enumerate(vals, 1):
        su.cell(r, c, v)
    for c in range(1, 9): su.cell(r, c).fill = INPUT
    su[f'I{r}'] = f'=IF(OR(C{r}="",D{r}="",E{r}=""),"",E{r}+INT(C{r}*D{r}))'
    su[f'J{r}'] = f'=IF(I{r}="","",I{r}-TODAY())'
    su[f'K{r}'] = (f'=IF(A{r}="","",IF(AND(F{r}<>"",F{r}<TODAY()),"EXPIRED — replace",'
                   f'IF(AND(F{r}<>"",F{r}-TODAY()<=30),"Expiring "&TEXT(F{r},"mmm d"),'
                   f'IF(I{r}="","Fill: unopened, lasts, counted on",'
                   f'IF(H{r}<>"",IF(TODAY()-H{r}>IF(G{r}="",5,G{r})+2,"Ordered "&TEXT(H{r},"mmm d")&" — did it arrive? Update count","Ordered "&TEXT(H{r},"mmm d")&" — on the way"),'
                   f'IF(J{r}<=0,"OUT — reorder now",'
                   f'IF(J{r}<=IF(G{r}="",5,G{r})+2,"ORDER TODAY — "&J{r}&" days left, delivery ~"&IF(G{r}="",5,G{r}),'
                   f'IF(J{r}<=IF(G{r}="",5,G{r})+Settings!$B$2,"Reorder this week","OK"))))))))')
    for col in 'EFHI': su[f'{col}{r}'].number_format = 'mmm d, yyyy'
    for c in range(1, 12): su.cell(r, c).border = thin
color_rules(su, f'K2:K{N+1}', 'K')

# ---------------- Care Calendar ----------------
ca = wb.create_sheet('Care Calendar')
head(ca, ['Check-up', 'Every (months)', 'Last done', 'Next due', 'Days until', 'STATUS'], [30, 14, 14, 14, 11, 30])
for i, (n, m) in enumerate([('Endocrinologist visit / A1C', 3), ('Eye exam (dilated)', 12), ('Foot exam', 12), ('Dental cleaning', 6),
                             ('Kidney labs', 12), ('Renew prescriptions', 12)], 2):
    ca.cell(i, 1, n); ca.cell(i, 2, m)
for r in range(2, 16):
    for c in (1, 2, 3): ca.cell(r, c).fill = INPUT
    ca[f'D{r}'] = f'=IF(OR(B{r}="",C{r}=""),"",EDATE(C{r},B{r}))'
    ca[f'E{r}'] = f'=IF(D{r}="","",D{r}-TODAY())'
    ca[f'F{r}'] = f'=IF(A{r}="","",IF(D{r}="","Fill: Last done",IF(E{r}<0,"OVERDUE — book it",IF(E{r}<=14,"Due in "&E{r}&" days — book it","OK"))))'
    ca[f'C{r}'].number_format = ca[f'D{r}'].number_format = 'mmm d, yyyy'
ca['A18'] = 'Common schedule only — change "Every (months)" to what your doctor says.'
color_rules(ca, 'F2:F15', 'F')

# ---------------- Travel ----------------
tr = wb.create_sheet('Travel')
head(tr, ['Item', 'You need', 'Pack (with extra)', 'You have (all places)', 'Short by'], [28, 11, 16, 18, 11])
for r in range(2, N + 2):
    s = r  # mirror supplies row
    tr[f'A{r}'] = f'=IF(Supplies!A{s}="","",Supplies!A{s})'
    tr[f'B{r}'] = f'=IF(OR(A{r}="",Settings!$B$5="",Supplies!D{s}=""),"",ROUNDUP(Settings!$B$5/Supplies!D{s},0))'
    tr[f'C{r}'] = f'=IF(B{r}="","",ROUNDUP(B{r}*(1+Settings!$B$6/100),0))'
    tr[f'D{r}'] = f'=IF(A{r}="","",SUMIF(Supplies!$A$2:$A${N+1},A{r},Supplies!$C$2:$C${N+1}))'
    tr[f'E{r}'] = f'=IF(C{r}="","",IF(C{r}>D{r},C{r}-D{r},"✓"))'
tr[f'A{N+3}'] = 'Set your trip length in Settings. Same item in two places? It adds them up (shows on each row).'

# ---------------- Savings Finder ----------------
sv = wb.create_sheet('Savings Finder')
head(sv, ['If your insurance is…', 'Option', 'What it is', 'How to get it'], [22, 34, 60, 40])
for row in [
 ('Medicare', 'Medicare $35 insulin cap', "Covered insulin costs no more than $35 per month's supply (federal law since 2023).", 'Charged more? Call your plan or 1-800-MEDICARE.'),
 ('Medicaid', 'Your state Medicaid plan', 'Insulin copays are usually very low or $0.', 'Call the number on your Medicaid card.'),
 ('Commercial / None', 'Lilly Insulin Value Program', '$35/month Lilly insulin for commercial insurance or no insurance (as offered in 2026).', 'Search "Lilly Insulin Value Program".'),
 ('Commercial / None', 'NovoCare (MyInsulinRx / Patient Assistance)', '$35 Novo insulin with commercial insurance; free for some uninsured with low income.', 'Search "NovoCare insulin".'),
 ('Commercial / None', 'Sanofi Insulins Valyou / Copay Program', '$35/month for uninsured; copay help for commercial.', 'Search "Sanofi Insulins Valyou".'),
 ('Anyone', 'GetInsulin.org (Beyond Type 1)', 'Free tool that matches you to your cheapest option.', 'Go to getinsulin.org.'),
 ('Commercial', "Your state's copay cap", 'Many states cap insulin copays on state-regulated plans.', 'Search "[your state] insulin copay cap".')]:
    sv.append(list(row))
    for c in range(1, 5): sv.cell(sv.max_row, c).alignment = Alignment(wrap_text=True, vertical='top')
sv.append([]); sv.append(['', 'Programs change. Written in 2026 — always confirm on the program\'s own site.'])

# ---------------- Letters ----------------
le = wb.create_sheet('Letters')
le.column_dimensions['A'].width = 34; le.column_dimensions['B'].width = 110
le.append(['Letter', 'Copy, paste into an email or doc, fill the [brackets]']); le['A1'].font = H; le['A1'].fill = HF; le['B1'].font = H; le['B1'].fill = HF
sys.path.insert(0, '.')
L = [
 ('Early refill override', 'To: [insurance or pharmacy]\nRe: Early refill request for [item]\n\nHello,\n\nI am asking for an early refill override for [item]. I have type 1 diabetes and this supply is necessary for my daily care. My supply will run out on [date]. Reason: [travel / lost or damaged / my doctor changed how much I use].\n\nPlease approve the override or tell me exactly what you need from me or my doctor ([doctor, phone]).\n\nThank you,\n[name] — DOB [date] — Member ID [id]'),
 ('Ask doctor to file prior authorization', "To: [doctor's office]\nRe: Prior authorization needed for [item]\n\nHello,\n\nMy insurance ([insurance], member ID [id]) says [item] needs a prior authorization. Could your office please submit it? My pharmacy/supplier is [name]. My supply runs out around [date].\n\nThank you,\n[name] — DOB [date]"),
 ('Appeal a denial', 'To: [insurance] — Appeals\nRe: Appeal of denial for [item]\n\nHello,\n\nI am appealing the denial of coverage for [item]. I have type 1 diabetes, and my doctor ([doctor]) has prescribed this as medically necessary. Please review this appeal and send me your decision in writing, with the specific policy used. A letter of medical necessity from my doctor is [attached / coming separately].\n\nClaim/reference number: [number]\n\nThank you,\n[name] — DOB [date] — Member ID [id]'),
 ('Formulary exception', "To: [insurance]\nRe: Formulary exception request for [item]\n\nHello,\n\nI am requesting a formulary exception so [item] is covered. My doctor ([doctor, phone]) can confirm why this product is needed for my care. Please tell me which forms my doctor needs to complete and the timeline for a decision.\n\nThank you,\n[name] — DOB [date] — Member ID [id]")]
for t, b in L:
    le.append([t, b]); le.cell(le.max_row, 2).alignment = Alignment(wrap_text=True, vertical='top'); le.row_dimensions[le.max_row].height = 190

# ---------------- Emergency Card ----------------
ec = wb.create_sheet('Emergency Card')
ec.column_dimensions['A'].width = 34; ec.column_dimensions['B'].width = 50
ec['A1'] = 'EMERGENCY CARD — print, cut out, keep in your wallet'; ec['A1'].font = Font(bold=True, size=13, color='9B1C12')
for i, (k, v) in enumerate([('Name', '=Settings!B3'), ('Medical', 'I have TYPE 1 DIABETES and use insulin.'),
                            ('If I seem confused, drunk, or pass out', 'I may have LOW BLOOD SUGAR. Call 911.'),
                            ('Emergency contact', '=Settings!B7'), ('Emergency contact', '=Settings!B8'), ('Doctor', '=Settings!B9')], 3):
    ec.cell(i, 1, k).font = Font(bold=True); ec.cell(i, 2, v)

wb._sheets.sort(key=lambda s: ['Start Here','Supplies','Settings','Care Calendar','Travel','Savings Finder','Letters','Emergency Card'].index(s.title))
wb.save(OUT)
print('saved', OUT, wb.sheetnames)
