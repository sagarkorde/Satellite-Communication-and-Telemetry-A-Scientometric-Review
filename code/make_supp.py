import csv, json
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from corpus import P, NAUTH, PUBLISHER, STREAMS
import cowords as cw
audit={r['paper_id']:r for r in csv.DictReader(open('data/paper_audit.csv',encoding='utf-8-sig'))}
A=json.load(open('data/authors.json'))
dom={'Aerospace':['Acta Astronautica','Advances in Space Research','CEAS Space Journal','Aerospace','IEEE Transactions on Aerospace and Electronic Systems'],
'Security and networking':['Computers & Security','International Journal of Information Security','Ad Hoc Networks','Computer Networks','Computer Communications','IEEE Communications Surveys & Tutorials','IEEE Open Journal of the Communications Society','IEEE Internet of Things Journal','IEEE Transactions on Network and Service Management','IEEE Transactions on Vehicular Technology','Journal of Network and Systems Management','Mobile Networks and Applications','International Journal of Critical Infrastructure Protection','SECURITY AND PRIVACY','IET Communications','IET Information Security','International Journal of Communication Systems','Telecom'],
'AI and computing':['Engineering Applications of Artificial Intelligence','Expert Systems with Applications','IEEE Transactions on Industrial Informatics','IEEE Transactions on Consumer Electronics','Journal of King Saud University Computer and Information Sciences','Journal of Big Data'],
'Multidisciplinary and data':['Sensors','Applied Sciences','IEEE Access','Scientific Reports','Scientific Data','PLOS ONE','Data in Brief','SoftwareX']}
inv={s:d for d,l in dom.items() for s in l}
DT={'A':'Research article','R':'Review','D':'Data or software paper'}
F='Arial'; hf=Font(name=F,bold=True,color='FFFFFF'); bf=Font(name=F); fill=PatternFill('solid',fgColor='1F3864')
thin=Side(style='thin',color='BFBFBF')
wb=Workbook()
ws=wb.active; ws.title='S1 Coded corpus'
hdr=['ID','First author','Year','Title','Source','Publisher','Venue domain','DOI','Document type','Research stream','Authors (n)','Countries','International co-authorship','Techniques','Data resources','Author keywords (normalised)']
ws.append(hdr)
for p in sorted(P):
    y,dt,st,cs,tech,ds,kw=P[p]
    norm=sorted(cw.docs.get(p,[]))
    ws.append([p,A[p][0][0],y,audit[p]['title'],audit[p]['source'],PUBLISHER[audit[p]['source']],inv[audit[p]['source']],audit[p]['doi'],DT[dt],f'{st} {STREAMS[st]}',NAUTH[p],'; '.join(sorted(set(cs))),'Yes' if len(set(cs))>1 else 'No','; '.join(tech) if tech else '—','; '.join(ds) if ds else '—','; '.join(norm) if norm else '(no author keywords)'])
widths=[6,16,7,60,34,16,22,36,20,40,10,30,14,36,36,50]
for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
for c in ws[1]: c.font=hf; c.fill=fill; c.alignment=Alignment(wrap_text=True,vertical='center')
for row in ws.iter_rows(min_row=2):
    for c in row: c.font=bf; c.alignment=Alignment(wrap_text=True,vertical='top'); c.border=Border(bottom=thin)
ws.freeze_panes='B2'; ws.auto_filter.ref=f'A1:P{ws.max_row}'
n=ws.max_row
# Indicators sheet with formulas
wi=wb.create_sheet('S2 Indicators')
R="'S1 Coded corpus'!"
rows=[('Indicator','Value','Note'),
('Papers',f'=COUNTA({R}A2:A{n})','Rows in S1'),
('Papers 2023',f'=COUNTIF({R}C2:C{n},2023)',''),('Papers 2024',f'=COUNTIF({R}C2:C{n},2024)',''),('Papers 2025',f'=COUNTIF({R}C2:C{n},2025)',''),('Papers 2026',f'=COUNTIF({R}C2:C{n},2026)','January to November 2026'),
('Research articles',f'=COUNTIF({R}I2:I{n},"Research article")',''),('Reviews',f'=COUNTIF({R}I2:I{n},"Review")',''),('Data or software papers',f'=COUNTIF({R}I2:I{n},"Data or software paper")',''),
]
for s,name in STREAMS.items(): rows.append((f'{s} {name}',f'=COUNTIF({R}J2:J{n},"{s}*")',''))
rows+=[('Authorships (sum of authors per paper)',f'=SUM({R}K2:K{n})',''),
('Mean authors per paper',f'=AVERAGE({R}K2:K{n})',''),
('Single-authored papers',f'=COUNTIF({R}K2:K{n},1)',''),
('Degree of collaboration',f'=COUNTIF({R}K2:K{n},">1")/COUNTA({R}A2:A{n})','Subramanyam (1983)'),
('Collaboration index',f'=SUMIF({R}K2:K{n},">1")/COUNTIF({R}K2:K{n},">1")','Mean authors per multi-authored paper'),
('Collaborative coefficient',f'=1-SUMPRODUCT(1/{R}K2:K{n})/COUNTA({R}A2:A{n})','Ajiferuke et al. (1988)'),
('Internationally co-authored papers',f'=COUNTIF({R}M2:M{n},"Yes")',''),
('Share internationally co-authored',f'=COUNTIF({R}M2:M{n},"Yes")/COUNTA({R}A2:A{n})',''),
('Distinct authors','265','Hand-disambiguated (see article, Section 5.3); not derivable from this sheet'),
]
for r in rows: wi.append(list(r))
for c in wi[1]: c.font=hf; c.fill=fill
for row in wi.iter_rows(min_row=2):
    for c in row: c.font=bf
wi.column_dimensions['A'].width=44; wi.column_dimensions['B'].width=12; wi.column_dimensions['C'].width=60
for row in wi.iter_rows(min_row=2):
    lab=row[0].value
    if lab in ('Mean authors per paper','Collaboration index'): row[1].number_format='0.00'
    if lab in ('Degree of collaboration','Collaborative coefficient'): row[1].number_format='0.00'
    if lab=='Share internationally co-authored': row[1].number_format='0.0%'
wi['B'+str(wi.max_row)].font=Font(name=F,color='0000FF')
# Thesaurus
wt=wb.create_sheet('S3 Keyword thesaurus')
wt.append(['Author keyword (as coded, lower case)','Normalised term','Retained in map (>= 3 papers)'])
keep=set(cw.keep)
for raw,norm in sorted(cw.TH.items()): wt.append([raw,norm,'Yes' if norm in keep else 'No'])
for raw in sorted(cw.DROP): wt.append([raw,'(removed as generic)','No'])
for c in wt[1]: c.font=hf; c.fill=fill
for row in wt.iter_rows(min_row=2):
    for c in row: c.font=bf
wt.column_dimensions['A'].width=44; wt.column_dimensions['B'].width=32; wt.column_dimensions['C'].width=28
# Codebook
wc=wb.create_sheet('S4 Codebook')
cb=[('Field','Definition'),
('ID','Identifier of the PDF in the corpus (P01–P65).'),
('Year','Publication year of the final issue as registered with Crossref; 2026 covers January to November.'),
('Document type','Research article: original empirical or design work. Review: survey, systematic or literature review. Data or software paper: dataset descriptor, benchmark or tool.'),
('Research stream','One primary stream per paper: S1 threat landscape, risk and security assessment; S2 machine-learning intrusion and threat detection; S3 telemetry anomaly detection and health monitoring; S4 datasets, benchmarks and tooling; S5 authentication, cryptography and access control; S6 physical-layer security and spoofing detection.'),
('Countries','Countries of all author affiliations (full counting at paper level). European Space Agency staff assigned to the host country of their establishment.'),
('International co-authorship','Yes when affiliations span more than one country.'),
('Techniques','Technique families used in the paper (multi-valued); reviews are left blank.'),
('Data resources','Datasets or data sources used in experiments (multi-valued).'),
('Author keywords (normalised)','Author keywords after thesaurus normalisation (S3); five papers have no author keywords.'),
('Coding','Single coder; ambiguous cases resolved by rereading the full text. Inter-coder reliability not measured.')]
for r in cb: wc.append(list(r))
for c in wc[1]: c.font=hf; c.fill=fill
for row in wc.iter_rows(min_row=2):
    for c in row: c.font=bf; c.alignment=Alignment(wrap_text=True,vertical='top')
wc.column_dimensions['A'].width=30; wc.column_dimensions['B'].width=110
out='supplementary/Supplementary_Coded_Corpus.xlsx'
wb.save(out); print(out, n-1)
