"""Add the Scopus-derived citation, coupling and direct-citation sheets (S9-S11)
to the supplementary workbook. Inputs: data/scopus_derived/*.csv written by scopus_analysis.py."""
import csv, sys
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.worksheet.formula import ArrayFormula
from corpus import P

WB = sys.argv[1] if len(sys.argv) > 1 else 'supplementary/Supplementary_Coded_Corpus.xlsx'
F = 'Arial'; hf = Font(name=F, bold=True, color='FFFFFF'); bf = Font(name=F); bb = Font(name=F, bold=True)
fill = PatternFill('solid', fgColor='1F3864')


def style(ws, widths, header_cols=None):
    for row in ws.iter_rows():
        for c in row:
            c.font = bf; c.alignment = Alignment(wrap_text=True, vertical='top')
    for c in ws[1][:header_cols]:
        c.font = hf; c.fill = fill; c.alignment = Alignment(wrap_text=True, vertical='center')
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = 'A2'


wb = load_workbook(WB)
for name in ('S9 Citations', 'S10 Coupling pairs', 'S11 Direct citations'):
    if name in wb.sheetnames:
        del wb[name]

cit = {r['paper_id']: r for r in csv.DictReader(open('data/scopus_derived/citations.csv'))}
pairs = list(csv.DictReader(open('data/scopus_derived/coupling_pairs.csv')))
direct = list(csv.DictReader(open('data/scopus_derived/direct_citations.csv')))

# S9 -------------------------------------------------------------------------
s9 = wb.create_sheet('S9 Citations')
s9.append(['ID', 'Year', 'Stream', 'In Scopus export', 'Scopus cited by', 'References in Scopus record',
           'Coupling cluster', 'Citation rank (helper)'])
for i, p in enumerate(sorted(P), start=2):
    c = cit.get(p)
    s9.append([p, P[p][0], P[p][2], 'Yes' if c else 'No',
               int(c['scopus_cited_by']) if c else None, int(c['references_in_record']) if c else None,
               c['coupling_cluster'] if c else 'Not indexed',
               f'=IF(D{i}="Yes",RANK(E{i},$E$2:$E$66,0)+COUNTIF($E$2:E{i},E{i})-1,"")'])
n = 66
summ = [
    ('Summary', None, None),
    ('Indexed papers', '=COUNTIF(D2:D66,"Yes")', 'Papers in the Scopus export'),
    ('Total citations', '=SUM(E2:E66)', 'Scopus "Cited by", export dated 25 November 2026'),
    ('Median citations', '=MEDIAN(E2:E66)', None),
    ('Uncited papers', '=COUNTIFS(D2:D66,"Yes",E2:E66,0)', None),
    ('h-index', '=SUMPRODUCT((D2:D66="Yes")*(E2:E66>=H2:H66))', 'Papers whose citations are at least their rank'),
    ('References in records', '=SUM(F2:F66)', None),
]
for y in (2023, 2024, 2025, 2026):
    summ.append((f'Median citations, {y} papers', ('ARRAY', f'=MEDIAN(IF((B2:B66={y})*(D2:D66="Yes"),E2:E66))'), None))
summ.append(('Papers 2025-2026 in export', '=COUNTIFS(D2:D66,"Yes",B2:B66,">=2025")', None))
for r, (lab, val, note) in enumerate(summ, start=1):
    s9.cell(r, 10, lab); s9.cell(r, 12, note)
    if isinstance(val, tuple):
        ref = f'K{r}'; s9[ref] = ArrayFormula(ref, val[1])
    elif val is not None:
        s9.cell(r, 11, val)
# cluster x stream cross-tab
r0 = len(summ) + 3
s9.cell(r0, 10, 'Coupling cluster by stream')
streams = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6']
for j, s in enumerate(streams):
    s9.cell(r0, 11 + j, s)
for k, cl in enumerate('ABC', start=1):
    s9.cell(r0 + k, 10, f'Cluster {cl}')
    for j, s in enumerate(streams):
        s9.cell(r0 + k, 11 + j, f'=COUNTIFS($G$2:$G$66,"{cl}",$C$2:$C$66,"{s}")')
s9.cell(r0 + 5, 10, 'Clusters from Louvain (seed 7) on cosine-normalised coupling; A = telemetry community. '
                    'Five papers absent from the Scopus export are marked Not indexed.')
style(s9, [8, 7, 8, 10, 10, 12, 12, 10, 2, 30, 12, 34, 8, 8, 8, 8], header_cols=8)
for c in ('J1',):
    s9[c].font = bb

# S10 ------------------------------------------------------------------------
s10 = wb.create_sheet('S10 Coupling pairs')
s10.append(['Paper A', 'Paper B', 'Stream A', 'Stream B', 'Pair type', 'Shared references', 'Coupled'])
for i, r in enumerate(pairs, start=2):
    s10.append([r['paper_a'], r['paper_b'], r['stream_a'], r['stream_b'], r['pair_type'], int(r['shared_refs']),
                f'=IF(F{i}>0,1,0)'])
last = len(pairs) + 1
s10.cell(1, 9, 'Pair type'); s10.cell(1, 10, 'Pairs'); s10.cell(1, 11, 'Coupled pairs')
s10.cell(1, 12, 'Share coupled'); s10.cell(1, 13, 'Mean shared references')
types = ['All', 'S3-S3', 'S2-S2', 'S2-S3', 'S1-S3', 'S3-S5', 'S3-S4', 'S1-S2']
for k, t in enumerate(types, start=2):
    s10.cell(k, 9, t)
    if t == 'All':
        s10.cell(k, 10, f'=COUNT(F2:F{last})'); s10.cell(k, 11, f'=SUM(G2:G{last})')
        s10.cell(k, 13, f'=AVERAGE(F2:F{last})')
    else:
        s10.cell(k, 10, f'=COUNTIF(E2:E{last},"{t}")')
        s10.cell(k, 11, f'=COUNTIFS(E2:E{last},"{t}",F2:F{last},">0")')
        s10.cell(k, 13, f'=AVERAGEIF(E2:E{last},"{t}",F2:F{last})')
    s10.cell(k, 12, f'=IF(J{k}>0,K{k}/J{k},0)'); s10.cell(k, 12).number_format = '0.0%'
    s10.cell(k, 13).number_format = '0.00'
s10.cell(len(types) + 3, 9, 'Shared references: cited works common to both reference lists, matched by first-author surname, '
                            'year and first seven title words. Pair types list the two primary streams in order.')
style(s10, [9, 9, 9, 9, 10, 11, 9, 2, 12, 9, 11, 11, 13])
for c in s10[1][8:13]:
    c.font = hf; c.fill = fill

# S11 ------------------------------------------------------------------------
s11 = wb.create_sheet('S11 Direct citations')
s11.append(['Citing paper', 'Cited paper', 'Citing stream', 'Cited stream'])
for r in direct:
    s11.append([r['citing'], r['cited'], r['citing_stream'], r['cited_stream']])
last = len(direct) + 1
rows = [('Direct citations', f'=COUNTA(A2:A{last})'),
        ('Between S2 and S3 (either direction)', f'=COUNTIFS(C2:C{last},"S2",D2:D{last},"S3")+COUNTIFS(C2:C{last},"S3",D2:D{last},"S2")'),
        ('Made by S3 papers', f'=COUNTIF(C2:C{last},"S3")'),
        ('Made by S3 papers to S3 or S4', f'=COUNTIFS(C2:C{last},"S3",D2:D{last},"S3")+COUNTIFS(C2:C{last},"S3",D2:D{last},"S4")')]
s11.cell(1, 6, 'Indicator'); s11.cell(1, 7, 'Value')
for k, (lab, f) in enumerate(rows, start=2):
    s11.cell(k, 6, lab); s11.cell(k, 7, f)
s11.cell(len(rows) + 3, 6, 'Citing papers are the 60 in the Scopus export; cited papers can be any of the 65. '
                           'Matches require the title key plus the first-author surname or a year within one year, and were checked by hand.')
style(s11, [11, 11, 11, 11, 2, 36, 9])
for c in s11[1][5:7]:
    c.font = hf; c.fill = fill

# codebook -------------------------------------------------------------------
cb = wb['S4 Codebook']
have = {r[0].value for r in cb.iter_rows()}
for k, v in [('Scopus cited by', 'Citation count in the Scopus export dated 25 November 2026; reported descriptively, not as impact.'),
             ('Coupling cluster', 'Louvain community (seed 7) of the bibliographic-coupling network, with coupling strength normalised by the geometric mean of the two reference-list lengths.'),
             ('Direct citation', 'A corpus paper whose Scopus reference list contains another corpus paper.')]:
    if k not in have:
        cb.append([k, v])
        for c in cb[cb.max_row]:
            c.font = bf; c.alignment = Alignment(wrap_text=True, vertical='top')
wb.save(WB)
print('saved', WB)
