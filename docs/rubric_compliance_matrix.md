# Rubric Compliance Matrix - SkyGuard AI

Legend: **Met** = implemented and verified; **Partial** = exists but incomplete;
**Not met** = absent; **N/A** = does not apply to this project's scope.

## Phase 0 - Project Proposal Document

| Requirement | Status | Evidence |
|---|---|---|
| Problem statement | Met | `docs/project_proposal.md` s1; `README.md` |
| Objectives | Met | `docs/project_proposal.md` s2 |
| Scope and exclusions | Met | `docs/project_proposal.md` s3 |
| Motivation and significance | Met | `docs/project_proposal.md` s4 |
| Proposed methodology | Met | `docs/project_proposal.md` s5 |
| System architecture | Met | `docs/project_proposal.md` s6; `src/` modules |
| Data sources | Met | `docs/project_proposal.md` s7; `docs/network_data_description.md` |
| Expected outcomes | Met | `docs/project_proposal.md` s8 |
| Tools and technologies | Met | `docs/project_proposal.md` s9; `requirements.txt` |
| Limitations and assumptions | Met | `docs/project_proposal.md` s10 |

## Phase 0 - Network Data Description

| Requirement | Status | Evidence |
|---|---|---|
| Dataset source and acquisition | Partial | Source undocumented in repo (`docs/network_data_description.md` s1) |
| Size, coverage, schema, fields | Met | `docs/network_data_description.md` s2; `outputs/validation_report.json` |
| Timestamp format and frequency | Met | hourly 2024, ISO-like; `src/config.py` `EXPECTED_FREQ` |
| Preprocessing and validation | Met | `src/data_validation.py`; `outputs/validation_report.json` |
| Sensor variables and known units | Partial | `temp`/`rhum` assumed; `pres` UNCONFIRMED (`src/config.py` `FIELD_METADATA`) |
| Synthetic fault generation | Met | `src/anomaly_injection.py`; `outputs/synthetic/injection_manifest.json` |
| Data-quality assumptions | Met | `docs/network_data_description.md` s7 |
| Reproducibility and limitations | Met | SHA-256 hash, seed 42, byte-identical reruns |

## Phase 1 - Preliminary Analysis Report

| Requirement | Status | Evidence |
|---|---|---|
| Descriptive statistics | Met | `docs/preliminary_analysis_report.md` s1; `outputs/validation_report.json` stats |
| Time-series plots | Met | `docs/figures/time_series_all.png`, `docs/figures/time_series_daily.png`, `docs/figures/monthly_boxplots.png` |
| Distributions and relationships | Met | `docs/figures/distributions.png`, `docs/figures/relationships.png` |
| Missing/duplicate/timestamp/interval checks | Met | `outputs/validation_report.json` (0/0/0/0) |
| Initial observations and unusual changes | Met | jump flags 21/53/213; `docs/preliminary_analysis_report.md` s5 |
| Interpretation of screening | Met | `docs/preliminary_analysis_report.md` s6 |
| Early findings and limitations | Met | `docs/preliminary_analysis_report.md` s7 |
| Degree distribution / centrality | Not met (N/A) | See `docs/rubric_scope_gap.md` - not applicable to this project |

## Phase 1 - Working Prototype

| Component | Status | Evidence / command |
|---|---|---|
| Data loading and validation | Met | `src/data_loader.py`, `src/data_validation.py`; `python -m src.data_validation` |
| Rule-based detection | Met | `src/rule_based_detector.py`; `python -m src.rule_based_detector` |
| Synthetic fault injection | Met | `src/anomaly_injection.py`; `python -m src.anomaly_injection` |
| Isolation Forest | Met | `src/isolation_forest_detector.py`, `src/preprocessing.py`; `python -m src.isolation_forest_detector` |
| Evaluation | Met | `src/evaluation.py`, `src/reporting.py`; `python -m src.evaluation` |
| Streamlit dashboard | Met (not browser-verified) | `app.py`, `src/dashboard.py`; `python -m streamlit run app.py` (HTTP 200 smoke test only) |

## Phase 2 - Final Analytical Report

| Requirement | Status | Evidence |
|---|---|---|
| Abstract | Met | `docs/final_analytical_report.md` |
| Introduction and problem definition | Met | same |
| Objectives and scope | Met | same |
| Related work (verified sources) | Not met | none verified in repo - stated explicitly |
| Dataset and preprocessing | Met | same; `docs/network_data_description.md` |
| System architecture | Met | same; `docs/project_proposal.md` s6 |
| Detection algorithms | Met | same s6 |
| Synthetic fault methodology | Met | same s7 |
| Experimental setup and split | Met | same s8 |
| Evaluation definitions and metrics | Met | same s9 |
| Results, tables, plots | Met | same s10; `outputs/evaluation/*.png` |
| Comparison of detectors | Met | same s11 |
| Discussion and interpretation | Met | same s12 |
| Limitations and threats to validity | Met | same s13 |
| Conclusion and future work | Met | same s14 |
| References (verified only) | Partial | none cited - stated explicitly |

## Phase 2 - Source Code Repository

| Requirement | Status | Evidence |
|---|---|---|
| Root README.md | Met (created this stage) | `README.md` |
| Clear project tree | Met | `README.md` |
| Windows install instructions | Met | `README.md` |
| Virtual-environment setup | Met | `README.md` |
| Dependency installation | Met | `requirements.txt` (pandas, numpy, scikit-learn, pytest, streamlit, matplotlib) |
| Data and artifact prerequisites | Met | `README.md` |
| Commands to run everything | Met | `README.md` |
| Test execution instructions | Met | `README.md` |
| Description of output files | Met | `README.md` |
| .gitignore coverage | Met | `.gitignore` (outputs/* ignored) |
| Reproducibility information | Met | hashes, seeds, byte-identical reruns documented |
| Known limitations and provenance | Met | `README.md`, `src/config.py` |
| Reproduce without destroying artifacts | Met | `README.md` s "Reproducing..." |

## Graph-network requirements

| Requirement | Status | Evidence |
|---|---|---|
| Degree distribution | Not met (N/A) | `docs/rubric_scope_gap.md` |
| Centrality metrics | Not met (N/A) | same |
| Network construction and visualization | Not met (N/A) | same |
| Community detection | Not met (N/A) | same |
| Network resilience evaluation | Not met (N/A) | same |

## Test and integrity verification

- Full suite: `python -m pytest -v` -> **204 passed** (14.65 s).
- Dataset SHA-256 unchanged: `8e4fbb897f5997f60387f3f6e9169927914eb3da291b6b842dffb68a4905897b`.
- Synthetic labels, model, and Stage 2-6 outputs not modified during this stage.
- Dashboard smoke test: `streamlit run app.py --server.headless true` returned HTTP 200.

## Overall compliance

Substantively complete for the ML/AWS anomaly-detection scope: all Phase 0, Phase 1,
and Phase 2 ML deliverables met except verified external citations (none
available) and the graph-network items, which are out of scope for this project
and require instructor clarification.
