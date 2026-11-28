"""Add sheets S12-S14 to the supplementary workbook:
S12 evidence chain per empirical paper and evaluation practice by stream,
S13 stream x document type x year, S14 the six adjacent-setting papers.
Run from the repository root:  python code/make_supp4.py [workbook]"""
import sys
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill

WB = sys.argv[1] if len(sys.argv) > 1 else 'supplementary/Supplementary_Coded_Corpus.xlsx'
F = 'Arial'; hf = Font(name=F, bold=True, color='FFFFFF'); bf = Font(name=F); bb = Font(name=F, bold=True)
fill = PatternFill('solid', fgColor='1F3864')
S1 = "'S1 Coded corpus'"


def style(ws, widths, header_rows=(1,)):
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None:
                c.font = bf; c.alignment = Alignment(wrap_text=True, vertical='top')
    for r in header_rows:
        for c in ws[r]:
            if c.value is not None:
                c.font = hf; c.fill = fill; c.alignment = Alignment(wrap_text=True, vertical='center')
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w


wb = load_workbook(WB)
for n in ('S12 Evidence chain', 'S13 Stream by type and year', 'S14 Adjacent papers'):
    if n in wb.sheetnames:
        del wb[n]
s1 = wb['S1 Coded corpus']
rows = {r[0]: r for r in s1.iter_rows(min_row=2, values_only=True)}

# ---- S12: evidence chain (observation -> label provenance -> endpoint -> claim)
OBS = {'S2': 'Network traffic records', 'S3': 'Spacecraft housekeeping telemetry', 'S6': 'Radio and navigation signals'}
OBS_X = {'P29': 'Onboard bus frames (CAN)', 'P35': 'Satellite anomaly records', 'P37': 'Simulated constellation telemetry',
         'P64': 'ISS life-support sensor data', 'P15': 'Simulated power-subsystem telemetry',
         'P07': 'Simulated spacecraft telemetry (NOS3/cFS)', 'P19': 'Flight telemetry (OPS-SAT)',
         'P32': 'Synthetic spacecraft telemetry', 'P63': 'Flight telemetry (annotation tool)'}
PROV = {'Annotated flight anomalies': 'Operator-annotated operational anomaly',
        'Operator-identified mission anomalies': 'Operator-annotated operational anomaly',
        'Injected physical faults (simulation)': 'Simulated or injected fault',
        'Injected synthetic anomalies': 'Simulated or injected fault',
        'Injected anomalies (simulated constellation)': 'Simulated or injected fault',
        'Induced drift (synthetic) and observed drift': 'Simulated or injected fault',
        'Recorded anomaly classes (reliability records)': 'Recorded anomaly class',
        'Terrestrial testbed attacks': 'Terrestrial testbed attack',
        'Vehicle-bus testbed attacks': 'Terrestrial testbed attack',
        'Simulated STIN attacks; terrestrial testbed attacks': 'Simulated network attack and terrestrial testbed attack',
        'Scripted adversarial scenarios (simulator)': 'Scripted attack in simulator',
        'Controlled legitimate and spoofed GPS signals': 'Controlled spoofing',
        'Collected legitimate and drone-spoofed LEO signals': 'Controlled spoofing',
        'Simulated legitimate and illegitimate transmitters': 'Controlled spoofing',
        'Transmitter identity (public dataset)': 'Transmitter identity',
        'Not determinable from text': 'Not determinable from text',
        'Inapplicable (annotation tool)': 'Inapplicable (annotation tool)'}
ENDPOINT = {'P13': 'Point-wise scores and warning time', 'P28': 'Point-wise scores and warning time',
            'P33': 'Point-wise scores and warning time', 'P31': 'Event-aware evaluation', 'P40': 'Event-aware evaluation',
            'P35': 'Record classification', 'P63': 'Inapplicable', 'P07': 'None reported (data paper)'}
MALICIOUS = {'Terrestrial testbed attack', 'Simulated network attack and terrestrial testbed attack',
             'Scripted attack in simulator', 'Controlled spoofing'}


def claim(p, st, prov):
    if p == 'P07': return 'Attack detection (data resource)'
    if p == 'P35': return 'Anomaly classification'
    if p == 'P63': return 'Annotation support'
    if st == 'S2': return 'Attack detection or classification'
    if st == 'S6': return 'Spoofing or transmitter authentication'
    return 'Fault or anomaly detection'


s12 = wb.create_sheet('S12 Evidence chain')
s12.append(['ID', 'Stream', 'Adjacent setting', 'Observation', 'Data resources', 'Label provenance',
            'Labels encode a malicious cause', 'Evaluation endpoint', 'False-alarm metric reported', 'Claim type',
            'Explainable AI', 'Federated learning'])
emp = [p for p, r in rows.items() if r[18] != 'Inapplicable']
for p in sorted(emp):
    r = rows[p]; st = r[9][:2]; prov = PROV[r[18]]
    s12.append([p, st, r[16], OBS_X.get(p, OBS.get(st, '')), r[14], prov, 'Yes' if prov in MALICIOUS else 'No',
                ENDPOINT.get(p, 'Point-wise scores'), 'Yes' if 'False alarms' in (r[20] or '') else 'No',
                claim(p, st, prov), r[23], r[24]])
last = len(emp) + 1
# summary by stream (formulas)
c0 = 14
heads = ['Stream', 'Empirical papers', 'Point-wise scores only', 'Warning time', 'Event-aware', 'False-alarm metric',
         'Malicious-cause labels', 'Explainable AI', 'Federated learning']
for j, h in enumerate(heads):
    s12.cell(1, c0 + j, h)
for i, st in enumerate(['S2', 'S3', 'S4', 'S6'], start=2):
    rng = lambda col: f'${col}$2:${col}${last}'
    s12.cell(i, c0, st)
    s12.cell(i, c0 + 1, f'=COUNTIF({rng("B")},"{st}")')
    s12.cell(i, c0 + 2, f'=COUNTIFS({rng("B")},"{st}",{rng("H")},"Point-wise scores")')
    s12.cell(i, c0 + 3, f'=COUNTIFS({rng("B")},"{st}",{rng("H")},"*warning time*")')
    s12.cell(i, c0 + 4, f'=COUNTIFS({rng("B")},"{st}",{rng("H")},"Event-aware*")')
    s12.cell(i, c0 + 5, f'=COUNTIFS({rng("B")},"{st}",{rng("I")},"Yes")')
    s12.cell(i, c0 + 6, f'=COUNTIFS({rng("B")},"{st}",{rng("G")},"Yes")')
    s12.cell(i, c0 + 7, f'=COUNTIFS({rng("B")},"{st}",{rng("K")},"Yes")')
    s12.cell(i, c0 + 8, f'=COUNTIFS({rng("B")},"{st}",{rng("L")},"Yes")')
s12.cell(7, c0, 'Rules: observation, label provenance, endpoint and claim are derived from the coded fields in S1 '
                '(Data resources, Label source, Metrics, Warning time, Event-aware metrics); single-coded. '
                'False-alarm metric = false-positive or false-alarm rate found by the text screen. '
                'Use of point adjustment was not coded. S2 = intrusion detection, S3 = telemetry anomaly detection, '
                'S4 = datasets and tooling, S6 = physical-layer security.')
s12.merge_cells(start_row=7, start_column=c0, end_row=7, end_column=c0 + 8)
s12.row_dimensions[7].height = 75
style(s12, [7, 7, 9, 26, 26, 28, 11, 22, 11, 24, 9, 9, 2, 9, 10, 11, 9, 9, 10, 11, 9, 10])
s12.freeze_panes = 'B2'

# ---- S13: stream x document type x year (formulas on S1)
s13 = wb.create_sheet('S13 Stream by type and year')
s13.append(['Stream', 'Document type', '2023', '2024', '2025', '2026', 'Total'])
types = ['Research article', 'Review', 'Data or software paper']
r = 2
for st in ['S1', 'S2', 'S3', 'S4', 'S5', 'S6']:
    for t in types:
        s13.cell(r, 1, st); s13.cell(r, 2, t)
        for j, y in enumerate([2023, 2024, 2025, 2026]):
            s13.cell(r, 3 + j, f'=COUNTIFS({S1}!$J$2:$J$66,"{st}*",{S1}!$I$2:$I$66,"{t}",{S1}!$C$2:$C$66,{y})')
        s13.cell(r, 7, f'=SUM(C{r}:F{r})')
        r += 1
s13.cell(r, 1, 'Total'); s13.cell(r, 1).font = bb
for j in range(5):
    col = chr(67 + j); s13.cell(r, 3 + j, f'=SUM({col}2:{col}{r - 1})')
s13.cell(r + 2, 1, '2026 covers January to November. Counts describe this purposive corpus, not field-level output.')
style(s13, [8, 22, 8, 8, 8, 8, 8])

# ---- S14: adjacent-setting papers
s14 = wb.create_sheet('S14 Adjacent papers')
s14.append(['ID', 'Citation', 'Setting', 'Primary stream', 'Why it is retained', 'How it is kept from being read as satellite evidence'])
ADJ = [
    ('P02', 'Alhoraibi et al. (2024)', 'GPS spoofing of unmanned aerial vehicles', 'S6',
     'Spoofing detection with adversarial training transfers to satellite navigation receivers.',
     'Its 98% accuracy is reported as a UAV result; counted under radio and navigation signal data in Table 3, not telemetry; excluded in Section 6.8.'),
    ('P03', 'Awad et al. (2023)', 'General network intrusion detection', 'S2',
     'Swarm-tuned LSTM detectors are part of the toolkit satellite intrusion detectors reuse.',
     'Evaluated on terrestrial benchmarks and counted as terrestrial testbed labels; excluded in Section 6.8.'),
    ('P10', 'Y. Hu et al. (2026)', 'IoT intrusion detection', 'S2',
     'Explainable gradient-boosted detection is reused for satellite-IoT traffic.',
     'Evaluated on ToN-IoT and counted as terrestrial testbed labels; excluded in Section 6.8.'),
    ('P16', 'Pinto et al. (2023)', 'Critical-infrastructure intrusion detection (survey)', 'S2',
     'Documents the KDD-99 and NSL-KDD benchmarks that satellite intrusion detectors inherit.',
     'Cited as background in Section 3.3; contributes no satellite result; excluded in Section 6.8.'),
    ('P17', 'Rehman et al. (2025)', 'Intrusion-detection benchmarks (review)', 'S2',
     'Its critique of imbalanced, dated benchmarks applies to the satellite studies that use them.',
     'Cited as background in Section 3.3; contributes no satellite result; excluded in Section 6.8.'),
    ('P64', 'Tappe et al. (2026)', 'Life-support system of the ISS COLUMBUS module', 'S3',
     'A crewed-spacecraft monitoring toolchain applies the same telemetry methods.',
     'Listed separately in the Table 3 note as ISS life-support data; label source coded as not determinable; excluded in Section 6.8.'),
]
for a in ADJ:
    s14.append(list(a))
s14.cell(len(ADJ) + 3, 1, 'All six are flagged "Yes" in the Adjacent setting column of S1.')
style(s14, [7, 20, 26, 9, 44, 52])

cb = wb['S4 Codebook']
have = {x[0].value for x in cb.iter_rows()}
for k, v in [('Observation (S12)', 'What the detector observes: spacecraft housekeeping telemetry, network traffic records, onboard bus frames, radio signals or anomaly records.'),
             ('Label provenance (S12)', 'Grouped origin of positive labels, separate from the data resource: operator-annotated operational anomaly, simulated or injected fault, scripted attack in simulator, terrestrial testbed attack, simulated network attack, controlled spoofing.'),
             ('Evaluation endpoint (S12)', 'Point-wise scores, point-wise scores with warning time, event-aware evaluation, or record classification.'),
             ('Claim type (S12)', 'What a positive result supports: fault or anomaly detection, attack detection or classification, spoofing or transmitter authentication.')]:
    if k not in have:
        cb.append([k, v])
        for c in cb[cb.max_row]:
            c.font = bf; c.alignment = Alignment(wrap_text=True, vertical='top')
wb.save(WB)
print('saved', WB)
