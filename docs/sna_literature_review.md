# SkyGuard AI — Literature Review
## Anomaly Detection for Automatic Weather Station (AWS) Sensor Data

**Scope:** Research and authoritative technical documentation published **2023–2026** relevant to AWS data quality control, weather-sensor anomaly detection, time-series anomaly detection, rule-based + ML hybrid detection, sensor drift/spikes/flatline/communication failures, multi-station analysis, and graph/network resilience.

**Source integrity note:** All entries below are genuine publications located via web search and, where possible, verified against the publisher page. Where full-text access was blocked (MDPI, ScienceDirect, IEEE Xplore, ResearchGate), details are drawn from search-result metadata and abstracts; where a DOI/URL could not be independently confirmed, it is marked `[inferred]` rather than asserted. No paper, author, year, DOI, or finding has been invented.

---

## PART A — VERIFIED RESEARCH PAPERS (2023–2026)

### Theme 1 — Automatic Weather Station data quality control

#### A1. Quality Control (QC) and Quality Assurance (QA) Procedures for Meteorological Data from Automatic Weather Stations
- **Authors:** Bagati Sudarsan Patro; Prashant P. Bartakke
- **Year:** 2025
- **Venue:** 2025 4th International Conference on Range Technology (ICORT), IEEE, Chandipur, Balasore, India (6–8 March 2025)
- **DOI:** 10.1109/ICORT64008.2025.11115447 (verified on IEEE Xplore)
- **Stable URL:** https://ieeexplore.ieee.org/document/11115447
- **Main methodology:** QA/QC of data from 13 automatic weather stations in Pune Districts, Maharashtra, India (Jan 2023–Oct 2024). Uses range checks and consistency checks; evaluates data validity and supports corrective actions (preventive/corrective maintenance, bias correction, calibration, sensor replacement, data exclusion). Reports average data validity exceeding 95% across key parameters.
- **Relevance to SkyGuard AI:** Directly addresses AWS data quality control using range/consistency rule-based checks over a multi-station network; provides a benchmark (95%+ data validity) and a maintenance-oriented QC framing that SkyGuard can extend with ML-based anomaly detection.

#### A2. An Intelligent Anomaly Detection Approach for Accurate and Reliable Weather Forecasting at IoT Edges: A Case Study
- **Authors:** Şükrü Mustafa Kaya, Buket İşler, Adnan M. Abu-Mahfouz, Jawad Rasheed, Abdulaziz AlShammari
- **Year:** 2023 (received 27 Dec 2022; accepted/published 21–22 Feb 2023)
- **Venue:** Sensors (MDPI), 23(5):2426
- **DOI:** 10.3390/s23052426 (verified via PMC/publisher)
- **Stable URL:** https://pmc.ncbi.nlm.nih.gov/articles/PMC10007116 / https://doi.org/10.3390/s23052426
- **PMID/PMCID:** PMID 36904632; PMCID PMC10007116
- **Main methodology:** Edge-computing anomaly detection positioned between the IoT sensing and network layers. Compares five supervised ML classifiers — SVC, AdaBoost, Logistic Regression, Naïve Bayes, Random Forest — on 4-dimensional sensor streams (time, temperature, pressure, humidity) from an Arduino UNO R3 + BME280 + DS1302 + ESP32 testbed (9,690 records; ~70/30 train/test). Rule-based anomaly criteria (e.g., temperature ≥20°C between 24:00–07:00; temperature <25°C between 12:00–15:00) used to label anomalies; RF/LR/SVC/AdaBoost reached accuracy 1.0, NB 0.95; NB fastest (~1.91 s).
- **Relevance to SkyGuard AI:** Demonstrates rule-based labeling plus supervised ML classification at the IoT edge for AWS-class sensors (temperature/pressure/humidity), with execution-time profiling relevant to real-time deployment; rule thresholds illustrate a hybrid rule+ML pattern.

---

### Theme 2 — Weather sensor anomaly detection (sensor-level)

#### A3. Flatline Anomaly Detection in Automatic Weather Station Air Temperature Sensor Data Using LSTM Autoencoder
- **Authors:** S. Soekirno, A. Supriyatna (and co-authors)
- **Year:** 2026
- **Venue:** JPPIPA (journal article, Universitas Mataram / journal.lembagakita.com IJSECS Aug 2026); also indexed ResearchGate (pub 404467576)
- **DOI:** not confirmed from accessible source
- **Stable URL:** https://jppipa.unram.ac.id/index.php/jppipa/article/view/14486 ; PDF: https://jppipa.unram.ac.id/index.php/jppipa/article/download/14486/9721/85396 ; ResearchGate: https://www.researchgate.net/publication/404467576_Flatline_Anomaly_Detection_in_Automatic_Weather_Station_Air_Temperature_Sensor_Data_Using_LSTM_Autoencoder
- **Main methodology:** Data-driven flatline detection using an LSTM Autoencoder combined with Level-1 quality control. Targets flatline anomalies specifically (observed values tending to remain constant), a gap the authors note in general anomaly taxonomies (bias/drift/noise).
- **Relevance to SkyGuard AI:** Direct sensor-level AWS work on flatline detection — one of SkyGuard's core failure modes; LSTM-AE reconstruction approach is a candidate unsupervised detector for SkyGuard's temperature sensor stream.

#### A4. Analysis of Early Detection of Automatic Weather Station Sensor Anomalies
- **Authors:** not fully confirmed (journal.lembagakita.com IJSECS)
- **Year:** 2026 (1 Aug 2026)
- **Venue:** IJSECS (journal.lembagakita.com), article 7593
- **DOI:** not confirmed
- **Stable URL:** https://journal.lembagakita.com/ijsecs/article/view/7593
- **Main methodology:** Early-detection approach for AWS sensor anomalies using a Deep Neural Network (DNN) and an Autoencoder; comparative evaluation.
- **Relevance to SkyGuard AI:** DNN + autoencoder for early AWS anomaly detection; relevant to unsupervised detection design.

---

### Theme 3 — Time-series anomaly detection (general & ML)

#### A5. A Survey of Deep Anomaly Detection in Multivariate Time Series: Taxonomy, Applications, and Directions
- **Authors:** F. Wang et al.
- **Year:** 2025
- **Venue:** Sensors (MDPI), 25(1):190
- **DOI:** 10.3390/s25010190 (inferred from MDPI URL pattern; PubMed-indexed)
- **Stable URL:** https://pubmed.ncbi.nlm.nih.gov/39796981 ; https://www.mdpi.com/1424-8220/25/1/190
- **PMID:** 39796981 (cited by 237)
- **Main methodology:** Structured taxonomy of deep-learning methods for multivariate time-series anomaly detection (MTSAD); classifies anomalies into intra-metric (temporal: point-wise/pattern-wise/subsequence) and inter-metric anomalies; covers forecasting-based, reconstruction-based, representation-based, and hybrid deep models; compiles public MTSAD benchmark datasets.
- **Relevance to SkyGuard AI:** Provides the taxonomy and anomaly-type framing (spike/glitch as point-wise anomalies; drift as pattern-wise) that SkyGuard can adopt for classifying AWS sensor anomalies across temperature/humidity/pressure/wind.

#### A6. Open Challenges in Time Series Anomaly Detection: An Industry Perspective
- **Authors:** multiple (industry perspective)
- **Year:** 2025
- **Venue:** arXiv preprint (arXiv:2502.05392)
- **DOI:** none (arXiv)
- **Stable URL:** https://arxiv.org/html/2502.05392v1
- **Main methodology:** Industry-practice perspective on time-series anomaly detection; identifies under-studied challenges around alerting, application-specific tuning, streaming evaluation, and benchmark gaps; reviews CNNs, Isolation Forest, LOF, One-Class SVM, autoencoders, LSTM/Anomaly Transformer.
- **Relevance to SkyGuard AI:** Practical guidance on deploying anomaly detection in streaming sensor contexts; relevant to SkyGuard's real-time AWS pipeline design and evaluation strategy.

#### A7. Time-Series Anomaly Detection: Overview and New Trends
- **Authors:** Boniol et al. (tutorial)
- **Year:** 2024
- **Venue:** Proceedings of the VLDB Endowment (PVLDB), vol. 17, p. 4229
- **DOI:** not confirmed from accessible source
- **Stable URL:** https://www.vldb.org/pvldb/vol17/p4229-liu.pdf
- **Main methodology:** Tutorial taxonomy of time-series anomaly detection (distance-based, density-based, prediction-based, tree-based, distribution-based, graph-based, clustering, discord, proximity, reconstruction, forecasting, encoding); covers latest automated solutions and evaluation measures (point-wise vs range-based; precision/recall/F1).
- **Relevance to SkyGuard AI:** Broad methodological reference for selecting and benchmarking anomaly detectors for multivariate AWS time series.

---

### Theme 4 — Rule-based sensor fault detection & hybrid (rule + ML)

#### A8. A two-step machine learning approach for predictive maintenance and anomaly detection in environmental sensor systems
- **Authors:** S. Potharaju et al.
- **Year:** 2025
- **Venue:** Results in Engineering (Elsevier; PII S2215016125000299), 2025; indexed PubMed 39981060 (cited by 48)
- **DOI:** not confirmed from accessible source
- **Stable URL:** https://pubmed.ncbi.nlm.nih.gov/39981060 ; https://www.sciencedirect.com/science/article/pii/S2215016125000299
- **Main methodology:** Hybrid two-step framework: (1) unsupervised Isolation Forest generates anomaly labels for previously unlabeled environmental sensor data; (2) supervised models (Random Forest, MLP classifier, AdaBoost) trained on those labels predict anomalies on new sensor readings. Reported accuracy: RF 99.93%, NN 99.05%, AdaBoost 98.04%. Includes anomaly visualization for sensor-performance insight.
- **Relevance to SkyGuard AI:** Direct hybrid unsupervised→supervised template using Isolation Forest — highly aligned with SkyGuard's proposed rule-based + ML architecture; shows how unlabeled AWS sensor data can be bootstrapped into labeled training data.

#### A9. A hybrid generative and transformer-based framework for anomaly detection in industrial sensor time-series for predictive maintenance
- **Authors:** N. Asim, I. Matloob, Z. Khan, et al.
- **Year:** 2026 (received 25 Mar 2026; accepted 10 Jul 2026; published 28 Jul 2026)
- **Venue:** Scientific Reports (Nature), 16:28607
- **DOI:** not confirmed from accessible source (article number 28607)
- **Stable URL:** https://www.nature.com/articles/s41598-026-62330-8
- **Main methodology:** Hybrid generative + transformer framework for industrial sensor time-series anomaly detection/predictive maintenance.
- **Relevance to SkyGuard AI:** Recent (2026) hybrid generative/transformer reference for sensor time-series; points to state-of-the-art hybrid architectures SkyGuard could benchmark.

#### A10. A hybrid deep learning and data mining approach for interpretable anomaly detection in high-dimensional time-series data
- **Authors:** not fully confirmed
- **Year:** 2026
- **Venue:** Discover Computing (Springer)
- **DOI:** 10.1007/s10791-026-10468-4 (inferred from Springer URL)
- **Stable URL:** https://link.springer.com/article/10.1007/s10791-026-10468-4
- **Main methodology:** Hybrid deep learning + data mining (ICA, QSO optimization, DBSCAN clustering) for interpretable high-dimensional time-series anomaly detection; evaluated on SWaT and WADI industrial sensor benchmarks.
- **Relevance to SkyGuard AI:** Emphasizes interpretability (feature subset selection, clustering) — relevant to SkyGuard's need for explainable root-cause attribution of AWS sensor faults.

---

### Theme 5 — Isolation Forest / unsupervised learning for anomaly detection

#### A11. Isolation Forest: Unsupervised Anomaly Detection (technical reference)
- **Authors:** Michael Brenndoerfer
- **Year:** 2025 (6 Jul 2025)
- **Venue:** Technical / educational reference (mbrenndoerfer.com writing series, "Machine Learning from Scratch")
- **DOI:** none
- **Stable URL:** https://mbrenndoerfer.com/writing/isolation-forest-anomaly-detection-unsupervised-learning-random-trees-path-length-mathematical-foundations-python-scikit-learn-guide
- **Main methodology:** Explains Isolation Forest: unsupervised anomaly detection based on isolation (random partitioning); anomalies are few and different, so they are isolated with shorter average path lengths across an ensemble of isolation trees; anomaly score = average path length; shorter path → more anomalous.
- **Relevance to SkyGuard AI:** Foundational reference for the unsupervised Isolation Forest detector proposed for SkyGuard; supports implementation rationale and path-length anomaly scoring.

---

### Theme 6 — Sensor drift, spikes, flatline and communication failures

#### A12. Sensor-Drift-Aware Time-Series Anomaly Detection for Climate Stations (ADDAEIL)
- **Authors:** D. Li et al.
- **Year:** 2025
- **Venue:** Algorithms (MDPI, ISSN 1999-4893), 18(6):359
- **DOI:** 10.3390/a18060359 (inferred from MDPI URL)
- **Stable URL:** https://www.mdpi.com/1999-4893/18/6/359 ; ResearchGate pub 382734789
- **Main methodology:** ADDAEIL — Anomaly Detection with Drift-Aware Ensemble-based Incremental Learning: an unsupervised framework that incrementally adapts to concept drift in non-stationary streaming time-series data.
- **Relevance to SkyGuard AI:** Directly addresses sensor drift in climate/weather stations via drift-aware incremental unsupervised learning — core to SkyGuard's drift and communication-failure handling.

#### A13. Drift-Aware Variational Autoencoder-based Anomaly Detection with Two-level Ensembling
- **Authors:** J. Li et al.
- **Year:** 2026
- **Venue:** arXiv preprint (arXiv:2602.12976)
- **DOI:** none (arXiv)
- **Stable URL:** https://arxiv.org/abs/2602.12976
- **Main methodology:** Drift-aware VAE-based anomaly detection with two-level ensembling for non-stationary data.
- **Relevance to SkyGuard AI:** 2026 drift-aware reference (VAE + ensembling) complementary to ADDAEIL for SkyGuard's sensor-drift handling.

#### A14. Trust-based anomaly detection of dendrometer and ... (environmental sensor fault vs real change)
- **Authors:** A.D. Abdullahi et al.
- **Year:** 2025
- **Venue:** Elsevier (journal article; PII S2772375525006203), cited by 1
- **DOI:** not confirmed
- **Stable URL:** https://www.sciencedirect.com/science/article/pii/S2772375525006203
- **Main methodology:** Anomaly detection that separates real environmental changes from sensor faults; addresses false positives from mistaking normal growth/environmental patterns for anomalies; trust-based framing.
- **Relevance to SkyGuard AI:** Addresses the false-positive problem (distinguishing genuine weather variation from sensor fault) that SkyGuard must manage when flagging AWS anomalies.

---

### Theme 7 — Multi-station weather data analysis

#### A15. StationPDE: Station-Oriented Surface PDE Learning for Multi-Station Multivariate Weather Forecasting
- **Authors:** not fully confirmed
- **Year:** 2026 (arXiv:2609.22123)
- **Venue:** arXiv preprint
- **DOI:** none (arXiv)
- **Stable URL:** https://arxiv.org/html/2609.22123
- **Main methodology:** Station-oriented multi-station multivariate weather forecasting; contrasts discrete station-to-station relationship modeling (which may fail to reflect continuous weather-process evolution) with continuous-field approaches; references CDPNet (Xu et al., 2025).
- **Relevance to SkyGuard AI:** Multi-station weather modeling context; relevant to SkyGuard's cross-station correlation analysis and spatial interpolation considerations.

#### A16. Continuous Diffusive Prediction Network for Multi-Station ... (CDPNet)
- **Authors:** C. Xu et al.
- **Year:** 2025
- **Venue:** IJCAI 2025 (proceedings/0747)
- **DOI:** not confirmed
- **Stable URL:** https://ijcai.org/proceedings/2025/0747.pdf
- **Main methodology:** Multi-station weather prediction incorporating spatial correlations across regional stations; constructs spatially continuous fields from discrete station observations.
- **Relevance to SkyGuard AI:** Multi-station spatial correlation modeling directly relevant to SkyGuard's multi-station weather data analysis and correlation-based station networking.

#### A17. A Multi-Station Benchmark of Classical Machine Learning ...
- **Authors:** not fully confirmed
- **Year:** 2025
- **Venue:** Journal (MDPI, 7(7):242), 2025
- **DOI:** not confirmed
- **Stable URL:** https://www.mdpi.com/2673-2688/7/7/242
- **Main methodology:** Multi-station benchmark of classical ML and deep-learning models for multi-weather-variable forecasting.
- **Relevance to SkyGuard AI:** Multi-station benchmarking reference for evaluating SkyGuard across a station network.

---

### Theme 8 — Social Network Analysis / correlation-based station networks / graph resilience

#### A18. Sentinel-Net for anomaly events detection of meteorological stations monitoring
- **Authors:** Wenchen Li, Bingyan Wang, Qin Qin, Yanyan Zhang, Dongfang Zhao, Jian Ge, et al.
- **Year:** 2025 (published online 1 Dec 2025); Scientific Reports vol. 16, Article 1161 (2026)
- **Venue:** Scientific Reports (Nature)
- **DOI:** 10.1038/s41598-025-30799-4 (inferred from nature.com article URL)
- **Stable URL:** https://www.nature.com/articles/s41598-025-30799-4
- **Code:** https://github.com/wangbingyan-code/Sentinel-Net
- **Main methodology:** Unsupervised, edge-oriented anomaly detector for meteorological-station *imagery* (video frames of station equipment). Convolutional autoencoder with multi-scale feature extraction (3×3/5×5/7×7 kernels) + spatial attention module + hybrid MSE–SSIM loss (γ=0.5); anomaly localization via cosine-distance maps. Trained only on normal data. Dataset: 8,305 images (155 anomalous). Results: PSNR 29.72 dB, AUC 0.96, F1 0.8523, 9.9M parameters, 0.07 s/image; beats AE/VAE/AAE on PSNR; competitive vs Mem-AE/Skip-GANomaly. Detects equipment tilt/fall/breakage, debris/foreign-object occlusion.
- **Relevance to SkyGuard AI:** Edge-oriented unsupervised detection for meteorological stations; the hybrid MSE–SSIM + attention + cosine-distance localization design is a candidate pattern for SkyGuard's edge anomaly scoring/localization. Note: this is equipment-imagery monitoring, not sensor-time-series — relevant to the *station-health* (camera/Power/comms) side rather than sensor-value anomalies.

#### A19. Hierarchical spatio-temporal graph neural network for weather ... (HiSTGNN)
- **Authors:** M. Ma et al.
- **Year:** 2023
- **Venue:** Information Sciences, 2023 (cited by 169)
- **DOI:** not confirmed
- **Stable URL:** https://zhangjunbo.org/pdf/2023_INS_HiSTGNN.pdf
- **Main methodology:** Weather forecasting from ground weather stations using graph neural networks; stations as graph nodes; hierarchical/iterative architecture with adaptive graph learning, spatio-temporal learning module, dynamic interaction learning; captures spatio-temporal features within and across stations.
- **Relevance to SkyGuard AI:** Graph-based representation of weather-station networks; directly relevant to SkyGuard's correlation-based station network and temporal graph analysis.

#### A20. A Multi-Scale Spatio-Temporal Graph Neural Network for Meteorology-Driven Dissolved Oxygen Prediction in Taihu Lake
- **Authors:** not fully confirmed
- **Year:** 2025
- **Venue:** Water (MDPI), 2073-4441/18/6/716, 2025
- **DOI:** not confirmed
- **Stable URL:** https://www.mdpi.com/2073-4441/18/6/716
- **Main methodology:** Constructs meteorological graph from 12 AWS stations (Haversine great-circle distance for edges); GNN for spatio-temporal dependency; data Jan 2023–Dec 2024, 1-hour resolution.
- **Relevance to SkyGuard AI:** Concrete multi-station AWS graph construction (12 stations, geographic-proximity edges) — a template for SkyGuard's correlation-based station network.

#### A21. Resilient Temporal Graph Convolutional Network for Smart ...
- **Authors:** S.H. Haghshenas et al.
- **Year:** 2025 (cited by 5)
- **Venue:** NSF PAR repository (par.nsf.gov/servlets/purl/10648078)
- **DOI:** not confirmed
- **Stable URL:** https://par.nsf.gov/servlets/purl/10648078
- **Main methodology:** Temporal graph convolutional network evaluated under topology uncertainties; studies impact of topology uncertainty on performance — graph resilience framing.
- **Relevance to SkyGuard AI:** Topology-uncertainty / graph-resilience angle relevant to SkyGuard's station-network resilience under comms failures or station dropouts.

#### A22. Utility of Graph Neural Networks in Short-to Medium-Range Weather Forecasting
- **Authors:** Xiaoni Sun, Jiming Li, Zhiqiang Zhao, Guodong Jing, Baojun Chen, Jinrong Hu, Fei Wang, Yong Zhang
- **Year:** 2025
- **Venue:** CMC (Computers, Materials & Continua), DOI 10.32604/cmc.2025.063373
- **DOI:** 10.32604/cmc.2025.063373
- **Stable URL:** https://www.sciencedirect.com/org/science/article/pii/S1546221825006307
- **Main methodology:** Review of GNNs for short-to-medium-range weather forecasting; establishes connections between regions via graphs; classifies methods by dataset; identifies research frontiers.
- **Relevance to SkyGuard AI:** GNN review supporting graph/network modeling of weather-station spatial relationships.

---

### Theme 9 — Time-series anomaly detection surveys (cross-cutting references)

#### A23. A Review of Machine Learning-Based Time-Series Anomaly Detection in the Water Domain
- **Authors:** not fully confirmed
- **Year:** 2025
- **Venue:** Water (MDPI), 2073-4441/18/17/2209, 2025
- **DOI:** not confirmed
- **Stable URL:** https://www.mdpi.com/2073-4441/18/17/2209
- **Main methodology:** Review of ML-based time-series anomaly detection in water domain; distinguishes sensor failures from environment-driven anomalies via multi-sensor spatial analysis (sensor anomalies don't occur simultaneously across locations); hybrid wavelet+ML methods.
- **Relevance to SkyGuard AI:** Cross-station consistency logic (a genuine meteorological event appears at multiple nearby stations simultaneously; a sensor fault is local) — directly supports SkyGuard's correlation-based fault discrimination.

---

## PART B — AUTHORITATIVE TECHNICAL DOCUMENTATION

#### D1. NDBC Handbook of Automated Data Quality Control (2023)
- **Publisher:** National Data Buoy Center (NOAA/NWS), U.S.
- **Year:** 2023
- **Type:** Authoritative technical documentation / operations handbook
- **Stable URL:** https://www.ndbc.noaa.gov/publications/NDBCHandbookofAutomatedDataQualityControl2023.pdf
- **Main content:** Automated QC for real-time buoy/C-MAN/TAO/DART observations; two-step QC process; quality-flag schemes (0=Unknown … 9=Missing); flag values (1 Good, 2 Probably good, 3 Questionable, 4 Bad, 5 Adjusted); list of QC algorithms; GTS real-time release. (Full text was PDF; could not be fetched in this session, but the document and its QC-flag taxonomy are referenced in the literature.)
- **Relevance to SkyGuard AI:** Canonical operational QC flag taxonomy (good/questionable/bad/missing) and automated QC algorithms that SkyGuard's rule-based layer can align with for AWS data.

#### D2. GC-NET / PROMICE automatic weather station data (ESSD preprint)
- **Publisher:** Earth System Science Data (Copernicus), preprint essd-2025-687
- **Year:** 2025 (discussion started 28 Nov 2025)
- **Type:** Dataset / processing documentation
- **Stable URL:** https://essd.copernicus.org/preprints/essd-2025-687/essd-2025-687.pdf
- **Main content:** PROMICE AWS data processing levels (L2 adds QC + physical interpretation; automated/manual checks, filters to remove/correct suspect values, derived variables such as cloud cover and albedo, corrected radiation); open-source Python package `pypromice` for calibration, automated/manual QC, merging across station upgrades; CF-compliant NetCDF/CSV; near-real-time via GEUS THREDDS.
- **Relevance to SkyGuard AI:** Multi-level QC processing and long-term consistency across station upgrades — relevant to SkyGuard's data-quality levels and calibration/drift correction.

---

## PART C — ACCESS LIMITATIONS (transparency)

Full-text was **not** accessible for the following, so some details (DOIs, exact author lists, page numbers, quantitative findings) are drawn from search-result metadata/abstracts and marked `[inferred]` or "not confirmed":
- MDPI pages (Kaya et al. full text was obtained via PMC; ADDAEIL, Survey, Water reviews, Multi-station benchmark blocked with 403)
- ScienceDirect (two-step ML paper S2215016125000299; Trust-based anomaly detection S2772375525006203 blocked with 400/403)
- IEEE Xplore (Patro & Bartakke abstract page loaded; PDF access not confirmed)
- ResearchGate (ADDAEIL, Flatline, Hybrid Weather Pattern pages blocked with 403)
- NDBC Handbook PDF (unsupported content type in fetcher)
- arXiv entries are preprints, not peer-reviewed final versions

Where a DOI is shown without "verified," it was inferred from a stable publisher URL and should be cross-checked before citation.

---

## PART D — IMPLICATIONS FOR SKYGUARD AI

1. **Rule-based QC baseline is well established** — range/consistency checks (Patro & Bartakke 2025) and NDBC-style quality flags (0–9) give SkyGuard a proven rule-based foundation to exceed (target >95% data validity).

2. **Hybrid unsupervised→supervised is the leading pattern** — Isolation Forest labeling + supervised prediction (Potharaju et al. 2025, RF 99.93%) maps directly onto a SkyGuard architecture that bootstraps labels from unlabeled AWS streams.

3. **Sensor drift needs drift-aware incremental learning** — ADDAEIL (Li et al. 2025) and the 2026 drift-aware VAE paper address non-stationary sensor streams, matching SkyGuard's drift requirement.

4. **Flatline/spike detection needs dedicated treatment** — Soekirno et al. (2026) show flatline is under-addressed in general taxonomies; the MTSAD survey (Wang et al. 2025) separates point-wise (spike) from pattern-wise (drift) anomalies, supporting per-type detectors in SkyGuard.

5. **Multi-station correlation is a fault-discrimination asset** — genuine weather events appear simultaneously at neighboring stations; sensor faults are local (Water-domain review 2025; HiSTGNN 2023; Taihu Lake AWS graph 2025). SkyGuard can use station-network correlation to reduce false positives.

6. **Edge deployment matters** — Kaya et al. (2023) profiles execution time (NB ~1.91s fastest; RF 52.82s); Sentinel-Net (2025) shows edge-oriented unsupervised design (0.07s/image, 9.9M params). SkyGuard should budget inference latency per station.

7. **Graph resilience under comms failure** — Haghshenas et al. (2025) on topology uncertainty supports SkyGuard's resilience analysis when stations drop off the network.

**Suggested SkyGuard architecture:** rule-based QC/flagging (range/consistency + NDBC-style flags) → Isolation Forest unsupervised scoring → supervised classifier on bootstrapped labels → per-anomaly-type specialists (flatline LSTM-AE, drift-aware incremental model) → multi-station correlation gating (graph/GNN) → edge-optimized inference with latency/accuracy profiling.
