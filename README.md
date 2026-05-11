# Predictive Maintenance Alert System

**Detect engine degradation before failure using statistical anomaly detection on NASA turbofan sensor data.**

A Python-based predictive maintenance tool that analyzes real NASA C-MAPSS turbofan engine sensor data, detects degradation patterns using statistical methods, predicts remaining useful life (RUL), and generates automated HTML reports with embedded visualizations.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikit-learn&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## The Problem

Unplanned machine downtime costs the global manufacturing industry an estimated **$50 billion annually**. Sensors on industrial equipment collect vast amounts of data, but most factories still operate reactively; fixing machines **after** they break. Predictive maintenance aims to detect anomalies **before** failure occurs, enabling planned interventions that reduce downtime, costs, and safety risks.

This project implements a complete predictive maintenance pipeline: from raw sensor data to actionable alerts and automated reports.

---

## Demo

### HTML Report
The system generates self-contained HTML reports with embedded visualizations for any engine:

```bash
python main.py --engine 42 --output reports/engine_42_report.html
```

![Report Header](Snaps/09_html_report_header.png)

![Report Tables](Snaps/10_html_report_tables.png)

![Report Recommendation](Snaps/11_html_report_recommendation.png)

---

## Architecture

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  NASA C-MAPSS    │────▶│  Feature          │────▶│  Anomaly         │
│  Sensor Data     │     │  Engineering      │     │  Detection       │
│  (21 sensors)    │     │  (104 features)   │     │  (Sigma Rules)   │
└──────────────────┘     └──────────────────┘     └──────────────────┘
                                                           │
                         ┌──────────────────┐              │
                         │  HTML Report     │◀─────────────┤
                         │  (Standalone)    │              │
                         └──────────────────┘     ┌──────────────────┐
                                                  │  RUL Estimation  │
                                                  │  (Regression)    │
                                                  └──────────────────┘
```

### Pipeline Stages

| Stage | Module | Description |
|-------|--------|-------------|
| 1. Data Loading | `src/data_loader.py` | Loads NASA C-MAPSS dataset, assigns column names, calculates RUL |
| 2. Visualization | `src/visualizer.py` | Sensor trend plots, engine comparisons, lifecycle distributions |
| 3. Feature Engineering | `src/health_index.py` | Rolling statistics, rate of change, composite health index (0-100) |
| 4. Anomaly Detection | `src/anomaly_detector.py` | Statistical sigma rules: NORMAL > WATCH > WARNING > CRITICAL |
| 5. RUL Estimation | `src/rul_estimator.py` | Linear regression on health index trend to predict remaining life |
| 6. Report Generation | `src/report_generator.py` | Self-contained HTML reports with embedded plots |

---

## Dataset

**NASA C-MAPSS Turbofan Engine Degradation Simulation Dataset**

- **Source**: [NASA Prognostics Data Repository](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data/resource/5224bcd1-ad61-490b-93b9-2817288accb8)
- **Subset**: FD001 (single operating condition, single fault mode)
- **Engines**: 100 run-to-failure simulations
- **Sensors**: 21 sensor channels per engine per cycle
- **Total rows**: 20,631
- **Industry use**: Benchmark dataset used by Bosch, Siemens, and researchers worldwide

### Why This Dataset?

C-MAPSS is the industry-standard benchmark for predictive maintenance research. It provides realistic multivariate time-series data with known ground truth (exact failure point), making it ideal for developing and validating anomaly detection algorithms. The FD001 subset was chosen for its simplicity (single fault mode) while still demonstrating all key concepts.

---

## Quick Start

### Prerequisites
- Python 3.10+

### Installation

```bash
git clone https://github.com/swayamjakhalekar-commits/Predictive-maintenance.git
cd Predictive-maintenance

pip install -r requirements.txt
```

Download the [NASA C-MAPSS dataset](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data/resource/5224bcd1-ad61-490b-93b9-2817288accb8) and place `train_FD001.txt` and `RUL_FD001.txt` in the `data/` folder.

### Generate a Report

The dataset contains **100 engines** (ID 1 to 100). You can analyze any engine by changing the `--engine` flag:

```bash
# Analyze Engine 42
python main.py --engine 42 --output reports/engine_42_report.html

# Analyze Engine 1 (default if no engine specified)
python main.py

# Analyze Engine 50 and save the report
python main.py --engine 50 --output reports/engine_50_report.html

# Analyze Engine 70 (shortest-lived engine)
python main.py --engine 70 --output reports/engine_70_report.html

# Analyze Engine 20 (longest-lived engine)
python main.py --engine 20 --output reports/engine_20_report.html
```

Each report is a standalone HTML file — open it in any browser. No server or internet needed.

### CLI Options

| Flag | Description | Default |
|------|-------------|---------|
| `--engine` | Engine ID to analyze (1-100) | 1 |
| `--data` | Path to training data file | `data/train_FD001.txt` |
| `--output` | Output HTML report path | `reports/engine_{id}_report.html` |

### Try Different Engines

Each engine has a different lifetime and degradation pattern. Here are some interesting ones to compare:

| Engine | Lifetime | Why It's Interesting |
|--------|----------|---------------------|
| Engine 1 | 192 cycles | Good baseline example |
| Engine 20 | 234 cycles | One of the longest-lived engines |
| Engine 42 | 196 cycles | Mid-range lifecycle |
| Engine 70 | 137 cycles | One of the shortest-lived, degrades fast |
| Engine 100 | 200 cycles | Last engine in the dataset |

---

## Project Structure

```
Predictive-maintenance/
├── data/
│   ├── train_FD001.txt          # NASA C-MAPSS training data
│   └── RUL_FD001.txt            # Ground truth RUL values
├── src/
│   ├── __init__.py
│   ├── data_loader.py           # Data loading and RUL calculation
│   ├── visualizer.py            # Matplotlib visualizations
│   ├── health_index.py          # Feature engineering and health index
│   ├── anomaly_detector.py      # Statistical anomaly detection
│   ├── rul_estimator.py         # Remaining useful life estimation
│   └── report_generator.py      # HTML report generation
├── reports/                     # Generated reports (HTML, PNG)
├── Snaps/                       # Project screenshots
├── main.py                      # CLI entry point
├── test.py                      # Quick testing script
├── requirements.txt             # Python dependencies
└── README.md
```

---

## Results

### Dataset Exploration

The system loads 20,631 rows of sensor data from 100 engines. Initial analysis revealed that 6 of 21 sensors are constant and carry no useful information, leaving 15 sensors for degradation detection.

![Dataset Summary](Snaps/01_dataset_summary.png)

### Sensor Visualization

Each engine's 15 useful sensors are plotted over its lifetime. Clear degradation trends are visible — some sensors trend upward, others downward — especially in the final cycles before failure.

![Engine 1 Sensors](Snaps/02_engine1_sensor_readings.png)

Comparing the same sensor across multiple engines shows that all engines degrade in a similar pattern, but at different rates and with different lifespans (128-362 cycles).

![Sensor Comparison](Snaps/03_sensor2_engine_comparison.png)

### Lifecycle Distribution

The lifecycle histogram shows most engines fail between 150-225 cycles, with a mean of 206 and median of 199. The right-skewed distribution means a few engines survive significantly longer.

![Lifecycle Distribution](Snaps/04_lifecycle_distribution.png)

### Feature Engineering and Health Index

104 features are engineered from 27 raw columns using rolling statistics, rate of change, and sensor normalization. These are combined into a single **Health Index** (0-100) that tracks each engine from healthy to failure.

![Feature Engineering](Snaps/05_feature_engineering_output.png)

![Health Index](Snaps/06_health_index_over_lifetime.png)

### Anomaly Detection

Statistical sigma rules classify every cycle into four severity levels. The system achieves a **100% detection rate** — all 100 engines are flagged CRITICAL before failure, with an average of **34 cycles warning** lead time.

![Anomaly Results](Snaps/07_anomaly_detection_results.png)

![Anomaly Plot](Snaps/08_anomaly_detection_plot.png)

### Key Metrics

| Metric | Value |
|--------|-------|
| Engines analyzed | 100 |
| Sensors used | 15 (6 constant sensors filtered out) |
| Features engineered | 104 (from 27 raw columns) |
| Anomaly detection rate | 100% (all engines flagged CRITICAL before failure) |
| Average warning lead time | 34 cycles before failure |
| Health index range | 0 (failure) to 100 (healthy) |

| Status | Rows | Percentage | Meaning |
|--------|------|-----------|---------|
| NORMAL | 16,274 | 78.9% | Engine operating within expected parameters |
| WATCH | 1,049 | 5.1% | Early deviation detected, monitor closely |
| WARNING | 830 | 4.0% | Significant deviation, plan maintenance |
| CRITICAL | 2,478 | 12.0% | Severe degradation, immediate action needed |

---

## How It Works

### 1. Health Index
Each sensor is normalized per engine (start-of-life = 0, end-of-life = 1), then averaged into a single **composite health index** scaled 0-100. This transforms 15 noisy sensor streams into one interpretable metric.

### 2. Anomaly Detection
A healthy baseline is established from the first 30 cycles of all engines. Each data point's deviation from this baseline is measured in standard deviations (z-score):
- **NORMAL**: < 2 sigma deviation
- **WATCH**: 2-2.5 sigma
- **WARNING**: 2.5-3 sigma
- **CRITICAL**: > 3 sigma

### 3. RUL Estimation
Linear regression is fitted on the last 30 cycles of the health index. The slope is extrapolated to estimate when the health index will cross the critical threshold (30), giving an estimated number of remaining cycles.

---

## Technologies

| Technology | Purpose |
|------------|---------|
| **Python 3** | Core language |
| **pandas** | Data manipulation, groupby, rolling statistics |
| **numpy** | Numerical operations |
| **matplotlib** | Sensor visualizations, embedded report plots |
| **scikit-learn** | Linear regression for RUL estimation |
| **Git + GitHub** | Version control and portfolio hosting |

---

## Skills Demonstrated

- **Python Programming**: File I/O, data structures, functions, CLI arguments, modular project design
- **pandas and numpy**: CSV loading, filtering, groupby, rolling statistics, data transformation
- **matplotlib**: Line plots, histograms, scatter plots, subplots, saving figures, base64 embedding
- **Data Analysis**: Feature engineering, trend detection, statistical methods
- **Anomaly Detection**: Threshold-based detection, sigma rules, composite scoring
- **Machine Learning**: Linear regression for RUL prediction (scikit-learn)
- **Industrie 4.0 Vocabulary**: Predictive maintenance, condition monitoring, RUL, health index

---

## Industrie 4.0 Context

This project demonstrates core concepts from the German Industrie 4.0 strategy:
- **Condition Monitoring**: Continuous tracking of equipment health via sensor data
- **Predictive Maintenance**: Detecting degradation before failure to enable planned interventions
- **Digital Twin**: The health index serves as a simplified digital representation of engine state
- **Data-Driven Decisions**: Automated reports with clear recommendations replace manual inspection

---

## Future Improvements

- **Live Monitoring Dashboard**: Integrate with **InfluxDB** (time-series database) and **Grafana** (real-time dashboards) via **Docker Compose** for a full industrial monitoring stack — the same toolchain used by Siemens, Bosch, and Continental in production environments
- **LSTM Neural Network**: Replace linear regression with LSTM for better RUL accuracy on non-linear degradation patterns
- **Multi-Fault Support**: Extend to FD002-FD004 datasets (multiple operating conditions and fault modes)
- **Real-Time Streaming**: Simulate live sensor data using Apache Kafka and process in real-time
- **REST API**: Flask/FastAPI endpoint for integration with factory MES systems
- **Edge Deployment**: Package for Raspberry Pi to run analysis directly at the machine level

---

## Author

**Swayam Jakhalekar**
M.Sc. Control, Computer and Communications Engineering
Technische Hochschule Mittelhessen, Friedberg

---

## License

This project is licensed under the MIT License. The NASA C-MAPSS dataset is publicly available from NASA's Prognostics Data Repository.