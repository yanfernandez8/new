"""Diabetes Insurance Cost Calculator — formulas only. Run: python3 t1d-autopilot/make_insurance_calc.py <out.xlsx>"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import FormulaRule
OUT = sys.argv[1] if len(sys.argv) > 1 else 'Diabetes-Insurance-Calculator.xlsx'
H, HF = Font(bold=True, color='FFFFFF'), PatternFill('solid', fgColor='2A7DE1')
Y = PatternFill('solid', fgColor='FFF9E6'); B = Font(bold=True)
wb = Workbook(); ws = wb.active; ws.title = 'Compare Plans'
ws.column_dimensions['A'].width = 52
for c in 'BCD': ws.column_dimensions[c].width = 20
ws.column_dimensions['E'].width = 60
ws['A1'] = 'Diabetes Insurance Cost Calculator — fill the yellow cells'; ws['A1'].font = Font(bold=True, size=14)
ws['A2'] = 'Shows your REAL yearly cost on each plan: premiums + what you pay for supplies, capped at the out-of-pocket max. Estimates only — not insurance advice.'
ws['A2'].alignment = Alignment(wrap_text=True); ws.row_dimensions[2].height = 30
ws.append([])
ws.append(['', 'Plan A', 'Plan B', 'Plan C', 'Where to find it']); [setattr(ws.cell(4, i), 'font', H) or setattr(ws.cell(4, i), 'fill', HF) for i in range(1, 6)]
rows = [
 ('Plan name', ['My current plan', '', ''], 'HR plan summary'),
 ('Premium per paycheck ($)', [170, '', ''], 'Your paystub / HR'),
 ('Paychecks per year (52 weekly, 26 every 2 weeks, 24 twice a month)', [52, 52, 52], 'Your paystub'),
 ('Deductible ($)', ['', '', ''], 'Plan summary ("SBC")'),
 ('Coinsurance after deductible (%) — e.g. 20', ['', '', ''], 'Plan summary'),
 ('Out-of-pocket max ($)', ['', '', ''], 'Plan summary — your worst-case year'),
 ('Specialist (endo) visit copay ($)', ['', '', ''], 'Plan summary'),
 ('Does your state insulin cap apply? (Yes/No)', ['Yes', '', ''], 'Ask HR: "Is this plan fully insured / state-regulated?"'),
 ('Insulin copay per insulin per month if NO cap ($)', ['', '', ''], 'Plan drug list'),
]
for label, vals, where in rows:
    ws.append([label] + vals + [where]); r = ws.max_row
    for c in range(2, 5): ws.cell(r, c).fill = Y
ws.append([])
ws.append(['YOUR SUPPLIES (same for every plan)', '', '', '', '']); ws.cell(ws.max_row, 1).font = B
sup = [('Number of different insulins (e.g. 2 for NovoLog + Tresiba)', 2, ''),
       ("State insulin cap per insulin per month ($) — Texas = 25", 25, 'diabetes.org state copay caps list'),
       ('CGM sensors full price per month BEFORE insurance ($)', '', 'Ask CVS: "What is the price before insurance?"'),
       ('Pen needles / other supplies full price per month ($)', '', 'Store-brand 4mm 32G is usually cheapest'),
       ('Endo visits per year', 4, '')]
sr = {}
for i, (label, v, where) in enumerate(sup):
    ws.append([label, v, '', '', where]); sr[i] = ws.max_row; ws.cell(ws.max_row, 2).fill = Y
ws.append([])
ws.append(['RESULTS (automatic)', 'Plan A', 'Plan B', 'Plan C', '']); [setattr(ws.cell(ws.max_row, i), 'font', H) or setattr(ws.cell(ws.max_row, i), 'fill', HF) for i in range(1, 6)]
n, cap, cgm, ndl, vis = (f'$B${sr[i]}' for i in range(5))
R = {}
def res(label, f):
    ws.append([label]); r = ws.max_row; R[label] = r
    for col in 'BCD':
        ws[f'{col}{r}'] = f(col); ws[f'{col}{r}'].number_format = '$#,##0'
res('Yearly premiums', lambda c: f'=IF({c}6="","",{c}6*{c}7)')
res('Insulin per year', lambda c: f'=IF({c}6="","",IF(UPPER(LEFT({c}12,1))="Y",{cap},N({c}13))*{n}*12)')
res('CGM + needles per year (through deductible + coinsurance)',
    lambda c: f'=IF({c}6="","",IF(({cgm}+{ndl})*12<=N({c}8),({cgm}+{ndl})*12,N({c}8)+(({cgm}+{ndl})*12-N({c}8))*N({c}9)/100))')
res('Doctor visits per year', lambda c: f'=IF({c}6="","",N({c}11)*{vis})')
ins, oth, dv = R['Insulin per year'], R['CGM + needles per year (through deductible + coinsurance)'], R['Doctor visits per year']
res('Out-of-pocket (capped at max)', lambda c: f'=IF({c}6="","",IF(N({c}10)=0,{c}{ins}+{c}{oth}+{c}{dv},MIN({c}10,{c}{ins}+{c}{oth}+{c}{dv})))')
oop = R['Out-of-pocket (capped at max)']; prem = R['Yearly premiums']
res('TOTAL YEARLY COST', lambda c: f'=IF({c}6="","",{c}{prem}+{c}{oop})')
tot = R['TOTAL YEARLY COST']
for c in range(1, 5): ws.cell(tot, c).font = Font(bold=True, size=13)
ws.append(['']); ws.append(['Cheaper than your current plan by'])
r = ws.max_row
for col in 'CD':
    ws[f'{col}{r}'] = f'=IF(OR({col}{tot}="",$B${tot}=""),"",$B${tot}-{col}{tot})'; ws[f'{col}{r}'].number_format = '$#,##0;[Red]-$#,##0'
ws.conditional_formatting.add(f'B{tot}:D{tot}', FormulaRule(formula=[f'AND(B{tot}<>"",B{tot}=MIN($B${tot}:$D${tot}))'], fill=PatternFill('solid', fgColor='D7F0E3')))
ws.append([]); ws.append(['BEFORE YOU SWITCH, CHECK:']); ws.cell(ws.max_row, 1).font = B
for t in ['☐ Your endocrinologist is in network', '☐ Dexcom is covered (pharmacy or DME)', '☐ Your insulins are on the drug list',
          '☐ The plan is state-regulated if you are counting on the state insulin cap', '☐ When you can switch (open enrollment or a life event)',
          'Estimates only. Not insurance or medical advice. Confirm with HR and the plan.']:
    ws.append([t])
wb.save(OUT); print('saved', OUT, 'total row', tot)
