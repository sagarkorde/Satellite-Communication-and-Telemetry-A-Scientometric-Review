import itertools, collections, json
import networkx as nx
from corpus import P, NAUTH
import cowords as cw
ADJ={'P02','P03','P10','P16','P17','P64'}
def thesaurus(kind):
    TH=dict(cw.TH)
    if kind in ('fixed','strict'):
        for k in ['gps','drones']: TH.pop(k,None)
    if kind=='strict':
        for k in ['attention mechanism','adversarial machine learning','consumer electronics','blockchain','merkle forest','tesla','transmitter fingerprinting','physical layer authentication','anonymous access','anonymous credentials','key mismatch attack','signal leakage attack','denial of service']: TH.pop(k,None)
    return TH
def analyse(kind='fixed',minf=3,exclude=set(),seed=7,verbose=False):
    TH=thesaurus(kind); docs={}
    for p,v in P.items():
        if not v[6] or p in exclude: continue
        docs[p]=set(TH.get(k.lower(),k.lower()) for k in v[6] if k.lower() not in cw.DROP)
    freq=collections.Counter(t for s in docs.values() for t in s)
    keep=[t for t,n in freq.items() if n>=minf]
    co=collections.Counter()
    for s in docs.values():
        for a,b in itertools.combinations(sorted(t for t in s if t in keep),2): co[(a,b)]+=1
    H=nx.Graph(); H.add_nodes_from(keep)
    for (a,b),w in co.items(): H.add_edge(a,b,weight=w*w/(freq[a]*freq[b]))
    cm=nx.community.louvain_communities(H,weight='weight',seed=seed)
    parts=set(tuple(sorted(tuple(sorted(c)) for c in nx.community.louvain_communities(H,weight='weight',seed=s))) for s in range(10))
    Q=nx.community.modularity(H,cm,weight='weight')
    zero=all(co.get(tuple(sorted((a,b))),0)==0 for a in ['telemetry','anomaly detection'] for b in ['intrusion detection','cybersecurity','cyber threats'])
    out=[]
    for c in sorted(cm,key=lambda c:-sum(freq[t] for t in c)):
        internal=[H[a][b]['weight'] for a,b in itertools.combinations(c,2) if H.has_edge(a,b)]
        external=[d['weight'] for a,b,d in H.edges(data=True) if (a in c)!=(b in c)]
        out.append(dict(terms=sorted(c,key=lambda t:-freq[t]),papers=sum(1 for s in docs.values() if s&c),centrality=round(10*sum(external),2),density=round(100*sum(internal)/len(c),2)))
    occ=sum(len(s) for s in docs.values())
    res=dict(kind=kind,minf=minf,docs=len(docs),occ=occ,distinct=len(freq),terms=len(keep),k=len(cm),stable=len(parts)==1,Q=round(Q,3),zero=zero,density_net=round(nx.density(H),3),clusters=out)
    return res
for kind in ['fixed','strict']:
    for m in [2,3,4]:
        r=analyse(kind,m); print(kind,m,{k:r[k] for k in ['docs','occ','distinct','terms','k','stable','Q','zero','density_net']})
r=analyse('fixed',3); print(json.dumps(r['clusters'],indent=0)[:3000])
r=analyse('fixed',3,exclude=ADJ); print('EXCL ADJ',{k:r[k] for k in ['docs','terms','k','stable','Q','zero']}); 
for c in r['clusters']: print('  ',c['terms'][:6],c['papers'],c['centrality'],c['density'])
