import collections, itertools, json
import networkx as nx
from corpus import P
TH = {}
def m(target,*src):
    for s in src: TH[s.lower()]=target
m('intrusion detection','intrusion detection','intrusion detection system','network intrusion detection')
m('anomaly detection','anomaly detection','early anomaly detection','unsupervised anomaly detection','deep anomaly detection','satellite anomaly','anomaly','anomaly score','anomaly detection metrics')
m('telemetry','satellite telemetry','telemetry','spacecraft telemetry')
m('satellite communication','satellite communication','satellite communication system','cps-satellite communication networks')
m('satellite network','satellite network','iot-satellite network','satellite access')
m('cybersecurity','cybersecurity','satellite cybersecurity','space security','satellite security','space system security','security','network security','space-ground security','wireless security','mobile security')
m('machine learning','machine learning','onboard machine learning')
m('deep learning','deep learning')
m('time series','time series','multivariate time series','irregular time series','time series forecasting')
m('transformer','transformer','attention mechanism')
m('explainable AI','explainable ai')
m('federated learning','federated learning','secure aggregation')
m('privacy','differential privacy','privacy','anonymous access','anonymous credentials')
m('authentication','authentication','intra-group authentication','authenticated key exchange','session key agreement','physical layer authentication','transmitter fingerprinting')
m('physical-layer security','physical layer security')
m('low earth orbit','low earth orbit','satellite constellation')
m('IoT','iot','satellite iot','consumer electronics')
m('cyber threats','cyberattack','cyber threats','satellite attacks','attack methods','attack methodology','vulnerabilities','denial of service','key mismatch attack','signal leakage attack')
m('threat modelling','threat modelling','graphical security models','security analysis')
m('risk assessment','risk assessment','penetration testing')
m('LLM','large language model','prompt engineering')
m('artificial intelligence','artificial intelligence','ai for security')
m('generative models','generative adversarial network','adversarial machine learning','autoencoder')
m('STIN','satellite-terrestrial integrated network')
m('health monitoring','health monitoring','fault detection','diagnosis','reconfiguration','supervision','reliability classification')
m('datasets & labels','dataset','synthetic data','labelled data','ground truth','annotation','annotation tool','tonl-iot','ton-iot','ops-sat','nos3')
m('spoofing','spoofing','drones','gps')
m('critical infrastructure/CPS','critical infrastructure','industrial control systems','scada','cyber-physical systems')
m('cryptography','cryptography','encryption','identity-based encryption','ring learning with errors','zero-knowledge proof','blockchain','merkle forest','tesla')
m('formal verification','formal methods','ban logic')
m('recurrent networks','lstm','gru')
m('statistical methods','arima','sarima','statistical process control','kolmogorov-smirnov test','data drift','signal decomposition','complexity deviation index')
m('classical ML','xgboost','support vector machine')
m('ground/space/link segments','ground segment','link segment','space segment')
DROP={'satellite','spacecraft','satellite systems','space technology','outer space','space policy','state of the art','literature survey','network architecture'}
docs={}
for p,v in P.items():
    kws=v[6]
    if not kws: continue
    s=set()
    for k in kws:
        kl=k.lower()
        if kl in DROP: continue
        s.add(TH.get(kl,kl))
    docs[p]=s
freq=collections.Counter(t for s in docs.values() for t in s)
keep=[t for t,n in freq.items() if n>=3]
print('docs',len(docs),'distinct normalized',len(freq),'kept',len(keep))
print(sorted(((t,freq[t]) for t in keep),key=lambda z:-z[1]))
G=nx.Graph()
for t in keep: G.add_node(t,freq=freq[t])
co=collections.Counter()
for s in docs.values():
    for a,b in itertools.combinations(sorted(t for t in s if t in keep),2): co[(a,b)]+=1
for (a,b),w in co.items(): G.add_edge(a,b,weight=w)
# equivalence index for clustering (Callon): e_ij = c_ij^2/(c_i c_j)
H=nx.Graph()
for (a,b),w in co.items(): H.add_edge(a,b,weight=w*w/(freq[a]*freq[b]))
for t in keep:
    if t not in H: H.add_node(t)
comms=nx.community.louvain_communities(H,weight='weight',seed=7,resolution=1.0)
res=[]
for i,c in enumerate(sorted(comms,key=lambda c:-sum(freq[t] for t in c))):
    c=set(c)
    internal=[H[a][b]['weight'] for a,b in itertools.combinations(c,2) if H.has_edge(a,b)]
    external=[d['weight'] for a,b,d in H.edges(data=True) if (a in c)!=(b in c)]
    dens=100*sum(internal)/len(c) if c else 0
    cent=10*sum(external)
    docsn=sum(1 for s in docs.values() if s & c)
    res.append({'cluster':i+1,'terms':sorted(c,key=lambda t:-freq[t]),'freq':sum(freq[t] for t in c),'docs':docsn,'centrality':round(cent,2),'density':round(dens,2)})
for r in res: print(r)
json.dump({'freq':dict(freq),'keep':keep,'clusters':res,'edges':[(a,b,w) for (a,b),w in co.items()]},open('results/cowords.json','w'),indent=1)
print('edges',G.number_of_edges(),'top pairs',co.most_common(12))
