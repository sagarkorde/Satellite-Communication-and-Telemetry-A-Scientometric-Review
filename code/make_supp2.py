import re, csv, json, collections
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill
from corpus import P
import cowords as cw
from sens import analyse, ADJ, thesaurus
F='Arial'; hf=Font(name=F,bold=True,color='FFFFFF'); bf=Font(name=F); fill=PatternFill('solid',fgColor='1F3864')
def style(ws,widths):
    for c in ws[1]: c.font=hf; c.fill=fill; c.alignment=Alignment(wrap_text=True,vertical='center')
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font=bf; c.alignment=Alignment(wrap_text=True,vertical='top')
    for i,w in enumerate(widths): ws.column_dimensions[chr(65+i) if i<26 else 'A'+chr(65+i-26)].width=w
    ws.freeze_panes='B2'
wb=load_workbook('supplementary/Supplementary_Coded_Corpus.xlsx')
ws=wb['S1 Coded corpus']
# country naming
for row in ws.iter_rows(min_row=2):
    c=row[11]; c.value=c.value.replace('USA','United States')
LABEL={**{p:'Terrestrial testbed attacks' for p in ['P01','P03','P10','P11','P41']},
 **{p:'Simulated STIN attacks; terrestrial testbed attacks' for p in ['P04','P18','P20','P23']},
 'P29':'Vehicle-bus testbed attacks',
 **{p:'Annotated flight anomalies' for p in ['P06','P08','P14','P19','P25','P26','P31','P34','P36','P38','P40']},
 **{p:'Operator-identified mission anomalies' for p in ['P13','P24','P28','P33']},
 'P15':'Injected physical faults (simulation)','P32':'Injected synthetic anomalies','P37':'Injected anomalies (simulated constellation)',
 'P35':'Recorded anomaly classes (reliability records)','P39':'Induced drift (synthetic) and observed drift','P64':'Not determinable from text',
 'P07':'Scripted adversarial scenarios (simulator)','P63':'Inapplicable (annotation tool)',
 'P02':'Controlled legitimate and spoofed GPS signals','P42':'Collected legitimate and drone-spoofed LEO signals','P56':'Simulated legitimate and illegitimate transmitters','P61':'Transmitter identity (public dataset)'}
MEAN={'Terrestrial testbed attacks':'Terrestrial attack','Simulated STIN attacks; terrestrial testbed attacks':'Simulated or terrestrial network attack','Vehicle-bus testbed attacks':'Vehicle-bus attack',
 'Annotated flight anomalies':'Operational flight anomaly','Operator-identified mission anomalies':'Known operational event','Injected physical faults (simulation)':'Physical fault','Injected synthetic anomalies':'Synthetic anomaly','Injected anomalies (simulated constellation)':'Simulated anomaly',
 'Recorded anomaly classes (reliability records)':'Recorded anomaly class','Induced drift (synthetic) and observed drift':'Data drift','Scripted adversarial scenarios (simulator)':'Simulated attack tactic',
 'Controlled legitimate and spoofed GPS signals':'Spoofed signal','Collected legitimate and drone-spoofed LEO signals':'Spoofed signal','Simulated legitimate and illegitimate transmitters':'Impersonating transmitter','Transmitter identity (public dataset)':'Transmitter identity'}
mets={'Accuracy':r'\baccuracy\b','Precision':r'\bprecision\b','Recall':r'\brecall\b|\bsensitivity\b','F1':r'F1|F-score|F-measure','False alarms':r'false[- ]positive rate|false alarm|\bFPR\b'}
WARN={'P13':'Reported','P28':'Reported','P33':'Reported','P35':'Inapplicable'}
EVENT={'P31','P40'}
SEC={'P05':'S1','P07':'S2','P19':'S3','P32':'S3','P63':'S3','P42':'S2','P56':'S5','P61':'S5','P22':'S6'}
XAI={'P06','P10','P18','P20','P35','P38'}; FL={'P11','P20','P23'}
new=['Adjacent setting','Secondary stream','Label source','Positive label means','Metrics reported (text screen)','Warning time','Event-aware metrics','Explainable AI','Federated learning']
for i,h in enumerate(new): ws.cell(row=1,column=17+i,value=h)
for r in range(2,ws.max_row+1):
    p=ws.cell(r,1).value; y,dt,st,cs,tech,ds,kw=P[p]
    empirical=p in LABEL
    t=open(f'txt/{p}_raw.txt',encoding='utf-8',errors='ignore').read()
    k=max(t.rfind('\nReferences\n'),t.rfind('\nREFERENCES\n'),t.rfind('R EFERENCES')); body=t[:k] if k>len(t)*0.4 else t
    m='; '.join(n for n,rx in mets.items() if len(re.findall(rx,body,re.I))>=2) if empirical and st in ('S2','S3','S6','S4') and p!='P63' else 'Inapplicable'
    warn=WARN.get(p,'Not reported' if (st in ('S2','S3') and dt=='A') else 'Inapplicable')
    vals=['Yes' if p in ADJ else 'No',SEC.get(p,''),LABEL.get(p,'Inapplicable'),MEAN.get(LABEL.get(p,''),'Inapplicable'),m or 'None found',warn,
          'Yes' if p in EVENT else ('No' if st in ('S2','S3') and dt=='A' else 'Inapplicable'),'Yes' if p in XAI else 'No','Yes' if p in FL else 'No']
    for i,v in enumerate(vals): ws.cell(r,17+i,value=v)
for i,w in enumerate([10,10,34,26,34,14,12,10,10]): ws.column_dimensions[chr(ord('Q')+i)].width=w
for row in ws.iter_rows(min_row=1):
    for c in row[16:]:
        c.font=hf if c.row==1 else bf; c.alignment=Alignment(wrap_text=True,vertical='top')
        if c.row==1: c.fill=fill
ws.auto_filter.ref=f'A1:Y{ws.max_row}'
# S2 distinct authors fix
wi=wb['S2 Indicators']
for row in wi.iter_rows(min_row=2):
    if row[0].value=='Distinct authors': row[1].value=266; row[2].value='Hand-disambiguated; see sheet S5 Author map'
    if row[0].value=='Wiley': pass
# S4 codebook additions
wc=wb['S4 Codebook']
for a,b in [('Adjacent setting','Yes for the six papers whose primary setting is not a satellite system (general or IoT intrusion detection, critical infrastructure, UAV GPS spoofing, ISS life support).'),
 ('Secondary stream','Optional second stream for papers that span two streams.'),
 ('Label source','Origin of the event labels used in evaluation (empirical detection and data papers only); Inapplicable otherwise.'),
 ('Positive label means','What a positive label denotes, derived from the label source.'),
 ('Metrics reported (text screen)','Metric names found at least twice in the body text, excluding references; screened automatically.'),
 ('Warning time','Reported, Not reported (applicable but absent) or Inapplicable (e.g., record classification, non-detection papers). Checked by reading.'),
 ('Event-aware metrics','Yes when event-level or less inflationary metrics are evaluated; checked by reading.'),
 ('Publisher','IET journals are published by Wiley and are labelled Wiley (IET).')]: wc.append([a,b])
for row in wc.iter_rows(min_row=2):
    for c in row: c.font=bf; c.alignment=Alignment(wrap_text=True,vertical='top')
# S5 author map
amap=json.load(open('data/author_map.json'))
s5=wb.create_sheet('S5 Author map'); s5.append(['ID','Position','Family name','Given name(s)','Disambiguated author key','Papers by this author'])
cnt=collections.Counter(a[4] for a in amap)
for p,pos,f,g,k in sorted(amap,key=lambda a:(a[0],a[1])): s5.append([p,pos,f,g,k,cnt[k]])
style(s5,[6,9,22,26,26,12])
# S6 keyword matrix & clusters
TH=thesaurus('fixed'); r3=analyse('fixed',3)
memb={t:i+1 for i,c in enumerate(r3['clusters']) for t in c['terms']}
s6=wb.create_sheet('S6 Keywords and clusters'); s6.append(['ID','Author keywords (as coded)','Normalised terms (once per paper)','Clusters touched'])
for p in sorted(P):
    kw=P[p][6]
    norm=sorted(set(TH.get(k.lower(),k.lower()) for k in kw if k.lower() not in cw.DROP))
    s6.append([p,'; '.join(kw) if kw else '(none)','; '.join(norm) if norm else '(none)',', '.join(str(x) for x in sorted(set(memb[t] for t in norm if t in memb))) or '—'])
s6.append([]); s6.append(['Cluster','Terms','Papers (non-exclusive)','Centrality; density'])
names=['Telemetry anomaly detection','Satellite threats and authentication','Machine-learning intrusion detection','Network protection and emerging AI']
for i,c in enumerate(r3['clusters']): s6.append([f'{i+1} {names[i]}','; '.join(c['terms']),c['papers'],f"{c['centrality']}; {c['density']}"])
style(s6,[30,60,60,22])
# S7 sensitivity
s7=wb.create_sheet('S7 Sensitivity'); s7.append(['Thesaurus','Minimum papers per term','Corpus','Papers with keywords','Terms retained','Clusters (seeds 0-4)','Telemetry cluster densest','Telemetry in niche quadrant','Zero co-occurrence holds'])
for kind in ['fixed','strict']:
    for m in [2,3,4]:
        for ex,lab in [(set(),'All 65'),(ADJ,'Excluding 6 adjacent')]:
            ks=set(); niche=set(); dens=set(); zero=set()
            for seed in range(5):
                r=analyse(kind,m,exclude=ex,seed=seed); tel=[c for c in r['clusters'] if 'telemetry' in c['terms']][0]
                cs=sorted(c['centrality'] for c in r['clusters']); ds=sorted(c['density'] for c in r['clusters']); n=len(cs)
                medc=(cs[(n-1)//2]+cs[n//2])/2; medd=(ds[(n-1)//2]+ds[n//2])/2
                ks.add(r['k']); niche.add(tel['centrality']<medc and tel['density']>medd); dens.add(tel['density']==max(ds)); zero.add(r['zero'])
            s7.append(['Main (GPS and drones unmerged)' if kind=='fixed' else 'Strict (synonyms and spelling only)',m,lab,r['docs'],r['terms'],', '.join(map(str,sorted(ks))),'Yes' if all(dens) else 'No','Yes' if all(niche) else 'No','Yes' if all(zero) else 'No'])
style(s7,[34,12,20,12,12,14,14,14,14])
# S8 recoding template
s8=wb.create_sheet('S8 Re-coding template')
s8.append(['ID','Title','Coder 1 stream','Coder 2 stream','Stream agree','Coder 1 label source','Coder 2 label source','Label agree'])
sample=['P12','P45','P04','P29','P06','P28','P07','P19','P51','P58','P42','P61']
ttl={ws.cell(r,1).value:(ws.cell(r,4).value,ws.cell(r,10).value,ws.cell(r,19).value) for r in range(2,ws.max_row+1)}
for i,p in enumerate(sample, start=2):
    t,stv,lab=ttl[p]; s8.append([p,t,stv,'',f'=IF(D{i}="","",IF(LEFT(C{i},2)=LEFT(D{i},2),1,0))',lab,'',f'=IF(G{i}="","",IF(F{i}=G{i},1,0))'])
n=len(sample)+1
s8.append(['Agreement','', '', '',f'=IF(COUNT(E2:E{n})=0,"",AVERAGE(E2:E{n}))','','',f'=IF(COUNT(H2:H{n})=0,"",AVERAGE(H2:H{n}))'])
s8.append(['Instructions','Stratified sample of two papers per stream. A second coder fills columns D and G (blue) without looking at C and F; agreement rows compute the share of matches. Report agreement and resolve disagreements by discussion.'])
style(s8,[12,60,30,16,10,34,20,10])
for r in range(2,n+1):
    for col in ['D','G']: s8[f'{col}{r}'].font=Font(name=F,color='0000FF'); s8[f'{col}{r}'].fill=PatternFill('solid',fgColor='FFFF00')
for col in ['E','H']: s8[f'{col}{n+1}'].number_format='0%'
wb.save('supplementary/Supplementary_Coded_Corpus.xlsx'); print('saved')
