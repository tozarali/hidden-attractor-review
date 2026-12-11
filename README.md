# Data and code: coded claims in recent hidden-attractor papers

Code and claim cards supporting the review *Hidden attractors: what the claim asserts, how the literature supports it, and how to test it* (A. Tozar; prepared for *Chaos, Solitons & Fractals*). The repository holds the claim cards, the verification ledger and the scripts used for the pull, the sampling, the audit and the calculations in Box A. The pull record, eligibility logs and audit tables are not part of this package.

**Status.** Draft package, not yet archived. A versioned release with a DOI (Zenodo) is planned; cite the DOI of the release once it exists. Card-level `verified` flags in `cards/` keep their own meaning (all card fields checked) and are not the same as the paper-level approval recorded in the ledger.

## Contents
| Path | What it is |
|---|---|
| `02_CODEBOOK.md`, `CARD_EXTRACTOR_INSTRUCTIONS.md` | Coding rules and the extraction instructions given to the language models |
| `cards/` | Claim cards of the backbone (L1), snowball (L2) and random-sample (L3) sources, the verification ledger and the change log |
| `code/` | Pull, sampling, audit and counting scripts; exact and numerical equilibrium checks |
| `paper/figures/code/` | Script and result record of the Box A calculation; scripts for the sampling-flow and evidence figures |

## Not included
No PDF or full text of any paper is included, and none is redistributed (copyright). The scripts that read the pull record, the eligibility logs or the full texts (`corpus_tables.py`, `l3_sample.py`, `apply_named_hidden.py`) are provided for transparency and need the corresponding local files, which are not part of this package.

## Reproducing what can be reproduced here
Python 3 with `numpy` and `matplotlib`.
1. `python3 paper/figures/code/F6_boxA_orbits.py` repeats the Box A calculation (fixed-step RK4, deterministic).
2. `python3 code/check_047_exact.py` repeats the exact equilibrium and Routh–Hurwitz check for the 23 systems of the multi-system paper and writes its table to `corpus/audit_L3/Y2_047_exact.csv` (the folder is created by the script's caller if missing).

## Provenance of the records
Screening, eligibility decisions and card extraction were supported by language models (Claude and OpenAI Codex); the author fixed the criteria and the rules and approved the results. Each ledger row records separately who checked the source, who entered the row and whether an author check is documented. Card files are working records: the `notes_tr` fields are in Turkish.

## Licence
Code: MIT (`LICENSE`). Cards and ledger: CC BY 4.0 (`LICENSE-DATA`).
