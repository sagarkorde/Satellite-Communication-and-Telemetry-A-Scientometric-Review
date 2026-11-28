# Documented database search: protocol

Purpose: test the corpus-based findings against a recorded search. Three questions:

1. Do papers that join spacecraft telemetry with intrusion or cybersecurity work exist outside the 65-paper corpus?
2. How many corpus papers does a recorded query retrieve (recall of the purposive corpus)?
3. Does the zero keyword co-occurrence between telemetry or anomaly detection and intrusion, cybersecurity or cyber threats still hold once eligible new papers are added?

## Database and date

- Scopus, Advanced search. Record the date and time of each run and the number of hits.
- Window: publication years 2023–2026. Run on or after 30 November 2026 so that the window matches the corpus cut-off.

## Queries

Run the three queries separately and export each as CSV with **all fields**, including Author keywords, Index keywords, References and Author(s) ID.

**Q1: bridge test (telemetry joined with security)**

```
TITLE-ABS-KEY ( ( satellite* OR spacecraft* OR cubesat* OR "space system*" ) AND telemetr* AND ( intrusion* OR cyber* OR attack* OR malicious OR spoof* OR hijack* OR "orbital manipulation" ) )
AND PUBYEAR > 2022 AND PUBYEAR < 2027 AND SRCTYPE ( j ) AND DOCTYPE ( ar OR re OR dp ) AND LANGUAGE ( english )
```

**Q2: telemetry anomaly detection (stream S3)**

```
TITLE-ABS-KEY ( ( satellite* OR spacecraft* OR cubesat* ) AND telemetr* AND ( "anomaly detection" OR "fault detection" OR "health monitoring" OR "anomal* detect*" ) )
AND PUBYEAR > 2022 AND PUBYEAR < 2027 AND SRCTYPE ( j ) AND DOCTYPE ( ar OR re OR dp ) AND LANGUAGE ( english )
```

**Q3: machine-learning intrusion and threat detection (stream S2)**

```
TITLE-ABS-KEY ( ( satellite* OR "space-ground" OR "space-air-ground" OR "satellite-terrestrial" OR cubesat* OR spacecraft* ) AND ( "intrusion detection" OR "threat detection" OR "attack detection" OR "cyber-attack detection" OR "cyberattack detection" ) AND ( "machine learning" OR "deep learning" OR "neural network*" OR "federated learning" OR "artificial intelligence" ) )
AND PUBYEAR > 2022 AND PUBYEAR < 2027 AND SRCTYPE ( j ) AND DOCTYPE ( ar OR re OR dp ) AND LANGUAGE ( english )
```

## Eligibility (same as the corpus)

Include: peer-reviewed English-language journal article, review or data paper, published 2023–2026, full text available, addressing the security, anomaly detection or health monitoring of space systems, or supplying methods that this literature reuses.

Exclude, with one recorded reason: (E1) not about space systems and no reused method; (E2) conference paper, preprint, thesis or book chapter; (E3) no full text; (E4) duplicate or erratum; (E5) outside 2023–2026; (E6) other (state it).

## Screening steps

1. Merge the three exports, remove duplicates by DOI (then by EID), and mark records already in the corpus (DOIs in `data/paper_audit.csv`).
2. Screen titles and abstracts of new records. Where possible, two screeners should screen independently and resolve disagreements by discussion; record both decisions.
3. Retrieve and assess the full text of records that pass; record the final decision and reason in `screening_log_template.csv`.
4. Code each included paper with the S1 scheme (stream, techniques, data resources, label source, metrics, keywords).

## Reporting (PRISMA-style flow)

| Step | Count |
|---|---|
| Records retrieved by Q1 / Q2 / Q3 | |
| Records after de-duplication | |
| Already in the corpus (recall of the corpus) | |
| New records screened on title and abstract | |
| Excluded on title and abstract (by reason) | |
| Full texts assessed | |
| Excluded after full text (by reason) | |
| New papers included | |

Then re-run the keyword co-occurrence, the title-and-abstract check, and the coupling and direct-citation analyses (`code/scopus_analysis.py`) on the corpus plus the new papers, and report the results with and without them. Known candidates: Karunathilake et al. (2026), *Array* 30, 100799 (author keywords include anomaly detection and cybersecurity); Yang et al. (2026), *Mathematics* 14(6), 1047 (intrusion detection on CuCD-ID telemetry).
