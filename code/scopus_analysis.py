"""Citation, coupling and direct-citation analysis from a Scopus CSV export.

Usage (from the repository root):
    python code/scopus_analysis.py <scopus_export.csv> data/scopus_derived

The Scopus export itself is not redistributed. Re-create it by exporting the
Scopus records of the DOIs listed in data/paper_audit.csv (CSV, all fields,
including "References" and "Author(s) ID").

Outputs (outdir, default ./out): citations.csv, coupling_pairs.csv,
direct_citations.csv, coupling_clusters.csv, summary.json
"""
import sys, os, re, csv, json, math, itertools, collections, unicodedata
import pandas as pd
import networkx as nx
from corpus import P                      # pid -> (year, doctype, stream, ...)

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.join(HERE, '..', 'data', 'paper_audit.csv')
AMAP = os.path.join(HERE, '..', 'data', 'author_map.json')


def norm(s):
    s = unicodedata.normalize('NFKD', str(s))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]', ' ', s.lower())


def split_refs(field):
    """Split a Scopus 'References' field into individual references.
    Author names are separated by '; ' too, so a token without ', ' that does
    not end a reference is joined to the next one."""
    out, cur = [], []
    for t in str(field).split('; '):
        cur.append(t)
        if ', ' in t or t.rstrip().endswith(')'):
            out.append('; '.join(cur)); cur = []
    if cur:
        out.append('; '.join(cur))
    return out


AUTH = re.compile(r"[A-Z][\w'\-\. ]*? (?:[A-Z]\.[-\s]?)+")


def ref_key(ref):
    """(first-author surname, year, first seven title words of >2 letters)."""
    yrs = re.findall(r'\((\d{4})\)', ref)
    year = yrs[-1] if yrs else ''
    parts = ref.split(', ')
    first = norm(parts[0].split('; ')[0]).split()
    sur = first[0] if first else ''
    title = ''
    for p in parts[1:]:
        if not AUTH.fullmatch(p.split('; ')[-1].strip()):
            title = p; break
    tw = [w for w in norm(title).split() if len(w) > 2][:7]
    return ((sur, year, ' '.join(tw)) if tw else None), title


def main(path, outdir='out'):
    os.makedirs(outdir, exist_ok=True)
    audit = {r['paper_id']: r for r in csv.DictReader(open(AUDIT, encoding='utf-8-sig'))}
    doi2pid = {a['doi'].lower().replace('https://doi.org/', ''): p for p, a in audit.items()}
    S = pd.read_csv(path, dtype=str).fillna('')
    S = S[S['Document Type'].str.lower() != 'erratum'] if 'Document Type' in S else S
    S['pid'] = S['DOI'].str.lower().map(doi2pid)
    C = S[S.pid.notna()].copy()
    stream = {p: P[p][2] for p in P}

    # citations ------------------------------------------------------------
    C['cites'] = pd.to_numeric(C['Cited by'], errors='coerce').fillna(0).astype(int)
    C['refs'] = C['References'].map(lambda f: len(split_refs(f)) if f else 0)
    s = sorted(C.cites, reverse=True)
    h = sum(1 for i, c in enumerate(s, 1) if c >= i)

    # reference keys and coupling -----------------------------------------
    K = {}
    for r in C.itertuples():
        ks = set()
        for ref in split_refs(r.References):
            k, _ = ref_key(ref)
            if k: ks.add(k)
        K[r.pid] = ks
    pids = sorted(K)
    pairs = {(a, b): len(K[a] & K[b]) for a, b in itertools.combinations(pids, 2)}

    def ptype(a, b):
        x, y = sorted([stream[a], stream[b]]); return f'{x}-{y}'

    with open(os.path.join(outdir, 'coupling_pairs.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['paper_a', 'paper_b', 'stream_a', 'stream_b', 'pair_type', 'shared_refs'])
        for (a, b), v in pairs.items():
            w.writerow([a, b, stream[a], stream[b], ptype(a, b), v])

    def pstats(t):
        ps = [v for (a, b), v in pairs.items() if ptype(a, b) == t]
        return {'pairs': len(ps), 'coupled': sum(v > 0 for v in ps),
                'mean_shared': round(sum(ps) / len(ps), 2) if ps else None}

    # direct citations among corpus papers: title-key prefix match, plus the
    # first-author surname or a publication year within one year -----------
    first = {}
    for a in json.load(open(AMAP)):
        if a[1] == 1:
            first[a[0]] = (norm(a[2]).split() or [''])[0]
    tkey = {p: ' '.join([w for w in norm(audit[p]['title']).split() if len(w) > 2][:7]) for p in P}
    D = set()
    for r in C.itertuples():
        for k in K[r.pid]:
            for q, tk in tkey.items():
                if (q != r.pid and len(k[2]) > 20 and tk.startswith(k[2][:40])
                        and (k[0] == first.get(q) or (k[1].isdigit() and abs(int(k[1]) - P[q][0]) <= 1))):
                    D.add((r.pid, q))
    D = sorted(D)
    with open(os.path.join(outdir, 'direct_citations.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['citing', 'cited', 'citing_stream', 'cited_stream'])
        for a, b in D: w.writerow([a, b, stream[a], stream[b]])

    # coupling clusters ------------------------------------------------------
    def graph(normalised=True):
        G = nx.Graph(); G.add_nodes_from(pids)
        for (a, b), v in pairs.items():
            if v > 0:
                G.add_edge(a, b, weight=v / math.sqrt(len(K[a]) * len(K[b])) if normalised else v)
        return G
    G = graph()
    cm = nx.community.louvain_communities(G, weight='weight', seed=7)
    Q = nx.community.modularity(G, cm, weight='weight')
    lab = {}
    for i, c in enumerate(sorted(cm, key=lambda c: (-sum(stream[p] == 'S3' for p in c), -len(c)))):
        for p in c: lab[p] = 'ABC'[i] if i < 3 else str(i)
    runs = {}
    for normalised in (True, False):
        outside, inside, sizes = collections.Counter(), collections.Counter(), collections.Counter()
        for seed in range(100):
            parts = nx.community.louvain_communities(graph(normalised), weight='weight', seed=seed)
            main = max(parts, key=lambda c: sum(stream[p] == 'S3' for p in c))
            sizes[sum(stream[p] == 'S3' for p in main)] += 1
            outside.update(p for p in pids if stream[p] == 'S3' and p not in main)
            inside.update(p for p in main if stream[p] not in ('S3', 'S4'))
        runs['normalised' if normalised else 'raw'] = {
            'runs': 100, 'telemetry_papers_in_main_cluster': dict(sizes),
            'S3_papers_outside (runs)': dict(outside), 'non_S3_S4_papers_inside (runs)': dict(inside)}

    with open(os.path.join(outdir, 'citations.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['paper_id', 'year', 'stream', 'scopus_cited_by', 'references_in_record', 'coupling_cluster'])
        for r in C.sort_values('pid').itertuples():
            w.writerow([r.pid, P[r.pid][0], stream[r.pid], r.cites, r.refs, lab[r.pid]])

    # concentration of S2-S3 coupling and secondary stream tags ---------------
    S2 = {p for p in pids if stream[p] == 'S2'}; S3 = {p for p in pids if stream[p] == 'S3'}
    bridge_count = collections.Counter()
    for (a, b), v in pairs.items():
        if v > 0 and {stream[a], stream[b]} == {'S2', 'S3'}:
            bridge_count[a if a in S2 else b] += 1
    bridges = [p for p, _ in bridge_count.most_common(2)]

    def cross(A, Bs, excl=()):
        ps = [v for (a, b), v in pairs.items() if a not in excl and b not in excl
              and ((a in A and b in Bs) or (a in Bs and b in A))]
        return {'pairs': len(ps), 'coupled': sum(v > 0 for v in ps)}
    # secondary stream tags as coded in S1 (column "Secondary stream")
    SECONDARY = {'P05': 'S1', 'P07': 'S2', 'P19': 'S3', 'P32': 'S3', 'P63': 'S3', 'P42': 'S2', 'P56': 'S5', 'P61': 'S5', 'P22': 'S6'}
    S2x = S2 | {p for p in pids if SECONDARY.get(p) == 'S2'}
    S3x = S3 | {p for p in pids if SECONDARY.get(p) == 'S3'}

    # direct citations relative to citations possible by publication date ----
    def citable(A, Bs):
        return sum(1 for a in A for b in Bs if a != b and a in set(pids) and P[b][0] <= P[a][0])
    allS2 = {p for p in P if stream[p] == 'S2'}; allS3 = {p for p in P if stream[p] == 'S3'}
    timing = {}
    for lab, A, Bs in [('S3->S3', allS3, allS3), ('S2->S2', allS2, allS2), ('S3->S2', allS3, allS2), ('S2->S3', allS2, allS3)]:
        timing[lab] = {'possible': citable(A, Bs), 'observed': sum(1 for a, b in D if a in A and b in Bs)}

    summary = {
        'indexed_papers': len(C), 'missing_from_export': sorted(set(P) - set(C.pid)),
        'export_records_outside_corpus': S[S.pid.isna()]['Title'].tolist(),
        'citations_total': int(C.cites.sum()), 'citations_median': float(C.cites.median()),
        'h_index': h, 'uncited': int((C.cites == 0).sum()),
        'median_by_year': C.assign(y=C.pid.map(lambda p: P[p][0])).groupby('y').cites.median().to_dict(),
        'references_total': int(C.refs.sum()),
        'pairs_total': len(pairs), 'pairs_coupled': sum(v > 0 for v in pairs.values()),
        'S3-S3': pstats('S3-S3'), 'S2-S2': pstats('S2-S2'), 'S2-S3': pstats('S2-S3'), 'S3-S5': pstats('S3-S5'),
        'S2-S3_bridging_papers': bridges,
        'S2-S3_without_bridges': cross(S2, S3, bridges),
        'S2-S3_with_secondary_tags': cross(S2x, S3x),
        'S2-S3_with_secondary_tags_without_bridges': cross(S2x, S3x, bridges),
        'direct_citations': len(D),
        'direct_citations_vs_possible_by_date': timing,
        'direct_S2_S3': sum(1 for a, b in D if {stream[a], stream[b]} == {'S2', 'S3'}),
        'direct_from_S3': dict(collections.Counter(stream[b] for a, b in D if stream[a] == 'S3')),
        'clusters_seed7': [dict(collections.Counter(stream[p] for p in c)) for c in cm], 'modularity': round(Q, 3),
        'telemetry_cluster_over_100_seeds': runs,
    }
    json.dump(summary, open(os.path.join(outdir, 'summary.json'), 'w'), indent=1, default=str)
    print(json.dumps(summary, indent=1, default=str))


if __name__ == '__main__':
    main(*sys.argv[1:])
