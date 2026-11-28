# AI-Driven Cybersecurity for Satellite Communication and Telemetry: A Scientometric Review (2023–2026)

Data, code and supplementary material for a scientometric review of 65 journal papers (2023–2026) on cybersecurity and telemetry anomaly detection for satellite systems. The manuscript is under review; this repository holds everything needed to check and reproduce its indicators.

## What the review finds

- The 65 papers are spread over 37 sources. Authorship is collaborative (4.63 authors per paper), but 87.2% of the 266 authors appear only once.
- Telemetry anomaly detection is the largest of six research streams (20 papers). It forms a dense but peripheral keyword cluster.
- Telemetry anomaly detection and machine-learning intrusion detection are separate communities on four independent signals:
  - **Venues:** 13 of 20 telemetry papers are in aerospace journals; none of the 12 intrusion-detection papers is.
  - **Authors:** no author publishes in both streams.
  - **Keywords:** telemetry or anomaly-detection keywords never co-occur with intrusion-detection, cybersecurity or cyber-threat keywords.
  - **References:** only 10% of telemetry–intrusion paper pairs share a cited work (2.8% without the two intrusion papers that cite telemetry studies). Neither stream cites the other: 10–12% of citations possible by publication date occur within streams, none of the 289 across them. The coupling network puts all telemetry papers in their own cluster.
- Telemetry detectors, including those on flight data, are evaluated against operational anomalies; intrusion detectors against terrestrial or simulated attack traffic. No study separates verified attacks from similar benign faults.
- These findings describe the corpus. A 2026 paper outside it joins anomaly detection and cybersecurity in its keywords, so a documented search (see `protocol/`) is the next test.

## Repository layout

| Path | Contents |
|---|---|
| `code/corpus.py` | Hand-coded corpus P01–P65: year, document type, primary stream, countries, techniques, data resources, author keywords; team sizes and publishers |
| `code/analyze.py` | Publication, source, authorship and country indicators → `results/indicators.json` |
| `code/cowords.py` | Original keyword thesaurus and co-word clustering → `results/cowords.json` |
| `code/sens.py` | Corrected and strict thesauri, frequency thresholds and the adjacent-paper exclusion (sensitivity runs) |
| `code/scopus_analysis.py` | Citation counts, bibliographic coupling, direct citations and coupling clusters from a Scopus CSV export |
| `code/make_supp.py`, `make_supp2.py`, `make_supp3.py`, `make_supp4.py` | Build the supplementary workbook (sheets S1–S14) |
| `code/authors_extra.py` | Author bylines taken from PDF first pages for papers not in `data/author_bylines.csv` |
| `data/paper_audit.csv` | DOI audit of the 65 papers (Crossref-verified 20 November 2026), with file checksums |
| `data/authors.json`, `data/author_map.json`, `data/author_bylines.csv` | Bylines and the disambiguated author keys for all 301 authorships |
| `data/scopus_derived/` | Tables derived from the Scopus export of 25 November 2026: `citations.csv`, `coupling_pairs.csv` (all 1,770 pairs), `direct_citations.csv`, `summary.json` |
| `supplementary/Supplementary_Coded_Corpus.xlsx` | Coded corpus, indicators, thesaurus, codebook, author map, keyword clusters, sensitivity runs, re-coding template, citations, coupling pairs, direct citations, evidence chain and evaluation practice by stream, stream × type × year, and the six adjacent-setting papers (S1–S14) |
| `protocol/` | Protocol for a documented Scopus search (queries, eligibility, PRISMA-style flow) and a screening-log template |

## Reproducing the analyses

Python 3.11 or later. Run every script from the repository root.

```bash
pip install -r requirements.txt
python code/analyze.py        # publication, authorship and country indicators
python code/cowords.py        # co-word clusters (original thesaurus)
python code/sens.py           # thesaurus, threshold and exclusion sensitivity
python code/scopus_analysis.py <scopus_export.csv> data/scopus_derived
python code/make_supp3.py     # refresh sheets S9–S11 of the workbook
python code/make_supp4.py     # refresh sheets S12–S14
```

`make_supp.py` and `make_supp2.py` rebuild sheets S1–S8. The metric screen in `make_supp2.py` reads text extracted from the PDFs with Poppler `pdftotext` into `txt/Pxx_raw.txt`.

## What is not included

- **Full texts.** The 65 PDFs are copyrighted. Each paper's DOI and SHA-256 checksum are in `data/paper_audit.csv`.
- **Raw Scopus records.** Abstracts, reference lists and author identifiers fall under the Scopus licence. To re-run `scopus_analysis.py`, export from Scopus the records for the DOIs in `data/paper_audit.csv`, as CSV with all fields, including References and Author(s) ID. The export of 25 November 2026 held 60 of the 65 papers (P20, P49, P50, P51 and P57 were absent), one erratum and two records outside the corpus. The script matches records by DOI and ignores the rest.

## Notes

- The corpus is purposive. It was assembled for a research project rather than retrieved by a recorded database query, so the indicators describe this corpus, not the whole field. The Scopus export was matched to the corpus; it is not a search.
- Citation counts cover short windows (37 of the 60 indexed papers are from 2025–2026). They are descriptive, not measures of impact.
- Louvain results depend on the random seed and node order. The scripts report the seed-7 partition and membership counts over 100 seeds.
