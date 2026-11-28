import csv, collections, json, itertools, math
from corpus import P, NAUTH, PUBLISHER, STREAMS
audit={r['paper_id']:r for r in csv.DictReader(open('data/paper_audit.csv',encoding='utf-8-sig'))}
out={}
# years
yrs=collections.Counter(P[p][0] for p in P); out['years']=dict(sorted(yrs.items()))
# check audit years agree
mism=[(p,P[p][0],audit[p]['year']) for p in P if str(P[p][0])!=audit[p]['year']]
out['year_mismatch']=mism
doct=collections.Counter(P[p][1] for p in P); out['doctype']=dict(doct)
st=collections.Counter(P[p][2] for p in P); out['streams']=dict(sorted(st.items()))
out['stream_year']={s:{y:sum(1 for p in P if P[p][2]==s and P[p][0]==y) for y in [2023,2024,2025,2026]} for s in STREAMS}
out['stream_doctype']={s:dict(collections.Counter(P[p][1] for p in P if P[p][2]==s)) for s in STREAMS}
# sources
src=collections.Counter(audit[p]['source'] for p in P)
out['n_sources']=len(src); out['sources_top']=src.most_common(12)
pub=collections.Counter(PUBLISHER[audit[p]['source']] for p in P); out['publishers']=pub.most_common()
missing=[audit[p]['source'] for p in P if audit[p]['source'] not in PUBLISHER]; out['pub_missing']=missing
# Bradford zones
ranked=src.most_common(); tot=65; cum=0; zones=[]
for s,n in ranked:
    cum+=n; zones.append((s,n,cum))
out['singletons']=sum(1 for s,n in ranked if n==1)
# authorship
na=[NAUTH[p] for p in P]; out['authorships']=sum(na); out['mean_auth']=sum(na)/65
s=sorted(na); out['median_auth']=(s[32]); out['single']=sum(1 for x in na if x==1)
multi=[x for x in na if x>1]
out['CI']=sum(multi)/len(multi); out['DC']=len(multi)/65
out['CC']=1-sum(1/x for x in na)/65
A=sum(na); out['MCC']=(A/(A-1))*(1-sum(1/x for x in na)/65)
out['auth_dist']=dict(sorted(collections.Counter(na).items()))
out['mean_auth_by_stream']={st_:round(sum(NAUTH[p] for p in P if P[p][2]==st_)/sum(1 for p in P if P[p][2]==st_),2) for st_ in STREAMS}
out['mean_auth_by_year']={y:round(sum(NAUTH[p] for p in P if P[p][0]==y)/yrs[y],2) for y in yrs}
# countries
cc=collections.Counter(c for p in P for c in set(P[p][3])); out['countries_full']=cc.most_common()
out['n_countries']=len(cc)
mcp=[p for p in P if len(set(P[p][3]))>1]; out['MCP']=len(mcp); out['MCP_list']=mcp
# fractional counting
fr=collections.defaultdict(float)
for p in P:
    cs=sorted(set(P[p][3]))
    for c in cs: fr[c]+=1/len(cs)
out['countries_frac']=sorted(((c,round(v,2)) for c,v in fr.items()),key=lambda z:-z[1])
# country mcp per country
out['country_mcp']={c:sum(1 for p in mcp if c in P[p][3]) for c,_ in cc.most_common(12)}
# country by stream for top countries
out['country_stream']={c:dict(collections.Counter(P[p][2] for p in P if c in P[p][3])) for c,_ in cc.most_common(8)}
# techniques
tech=collections.Counter(t for p in P for t in set(P[p][4])); out['tech']=tech.most_common()
out['tech_stream']={s_:dict(collections.Counter(t for p in P if P[p][2]==s_ for t in set(P[p][4]))) for s_ in STREAMS}
ds=collections.Counter(d for p in P for d in set(P[p][5])); out['datasets']=ds.most_common()
# keywords
kwp=[p for p in P if P[p][6]]; out['papers_with_kw']=len(kwp)
allkw=[k.lower() for p in kwp for k in P[p][6]]; out['kw_tokens']=len(allkw); out['kw_unique']=len(set(allkw))
json.dump(out,open('results/indicators.json','w'),indent=1,default=str)
for k,v in out.items(): print(k,':',v)
