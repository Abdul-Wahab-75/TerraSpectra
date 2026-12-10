# 🌿 TerraSpectra: Hyperspectral Crop Disease Forecasting

**Intelligent Hyperspectral Plant Health Monitoring & Disease Severity Classification**  
*Academic Internship Project — Infotact Solutions (Data Science & Machine Learning)*

---

## 📋 Overview

**TerraSpectra** diagnoses foliar plant disease severity and detects pre-symptomatic biochemical stress using narrow-band hyperspectral reflectance spectroscopy across two audited datasets:

1. **Primary Dataset — Tomato Bacterial Wilt (*Ralstonia solanacearum*):**
   - **293 tomato plant specimens**, **180 usable VNIR bands (400–1000 nm, ~3.35 nm resolution)** captured with a Specim IQ camera.
   - **5 severity classes:** `Level 0: Healthy` (120) through `Level 4: Severe Wilt 67–100%` (33).
2. **Secondary Exploratory Dataset — Pine Wilt Disease (*Bursaphelenchus xylophilus*):**
   - **11 longitudinal observation dates** (`2024.07.03`–`2024.08.08`, Days 0–36) spanning **2,051 common bands (350–2400 nm)**.
   - Evaluated using **ATSI temporal sensitivity**, **Mann-Kendall monotonic trend tests**, and **Sequential $UF_k/UB_k$ abrupt-change detection**.

> **Scientific Honesty Boundary:** The primary Tomato dataset contains single-time-point cross-sectional snapshots, so it performs **current-state severity classification & pre-symptomatic detection**, not temporal future forecasting. The Pine Wilt dataset is a forestry pathology time-series with 2 branch trajectories (`Young Needles` vs `Mature Needles`), supporting statistical trend & early-onset detection rather than multi-plant supervised forecasting.

---

## 🏆 Benchmark Results (Held-Out Stratified Test `N=59`, 20-D Hybrid Features)

All classical ML models operate on a leakage-free **20-D Hybrid feature space** (**8 PCA components** capturing 99.95% variance + **12 physiological optical biomarkers**: `NDVI`, `NDRE`, `PRI`, `CI_green`, `CI_rededge`, `WBI`, `REP_nm`, `Chl_Depth`, Mean, Std, Skew, Kurtosis).

| Model | Feature Space | Accuracy | Macro F1 | Balanced Acc | Highlight |
|---|---|---|---|---|---|
| **Random Forest (Champion)** | **20-D Hybrid** | **83.05%** | **0.8508** | **86.43%** | **0 / 59 severe errors ($\|\Delta\| \ge 2$)** |
| Random Forest Optimized | 20-D Hybrid | 79.66% | 0.8167 | 0.8274 | Tuned regularized ensemble |
| Logistic Regression | 20-D Hybrid | 77.97% | 0.7705 | 0.7881 | Multinomial baseline |
| SVM Optimized ($C=10$) | 20-D Hybrid | 76.27% | 0.7514 | 0.7607 | RBF boundary |
| SVM Baseline ($C=1$) | 20-D Hybrid | 72.88% | 0.7047 | 0.7179 | Default RBF |
| Majority Null Predictor | None | 40.68% | 0.1157 | 0.2000 | Trivial class-0 predictor |
| PyTorch 1D-CNN (Deep Learning) | 180 Raw Bands | 11.86% | 0.1108 | 0.2286 | Overfits on small $N_{train}=234$ |

- **Exact Explainability:** Local Tree-Path attribution (`max reconstruction error = 7.77e-16`) + held-out permutation importance (`PRI` Macro F1 drop = `0.0978`).
- **System Latency:** `34.17 ms` cold load, `53.41 ms` mean single-spectrum inference, `110.82 ms` explainable inference.

---

## 🚀 Quick Start (Run From `main project/`)

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run all 12 integrated pytest suites (including Streamlit UI workflow tests)
pytest tests/ -v

# 3. Launch the 5-page interactive Streamlit dashboard
streamlit run app.py
# (or: streamlit run dashboard/app.py)
```

> **Note for Cloned GitHub Repos:** Because `.gitignore` excludes the 864 MB `data/raw/` directory, cloned repos automatically run all 5 dashboard pages and all 12 `pytest` tests using the committed `data/processed/` cache (`0.81 MB`), trained models (`2.38 MB`), and `reports/` tables (`3.23 MB`).

---

## 👥 Team Ownership

| Member | Primary Responsibility inside `main project/` |
|---|---|
| **Meet** | Data ingestion & fallback cache (`src/data/`), ExperimentTracker (`src/utils/experiment_tracker.py`), Inference Pipeline (`src/models/pipeline.py`), Temporal Loader (`src/forecasting/temporal_loader.py`), End-to-End QA |
| **Prince** | SNV & Savitzky-Golay preprocessing (`src/preprocessing/`), 8-PCA reduction, 12 Physiological Biomarkers & Hybrid pipeline (`src/features/`), Wavelength attribution & Pine Wilt ATSI (`src/forecasting/temporal_indices.py`) |
| **Shravani** | Stratified leakage-free splitting (`split_manager.py`), LR/RF/SVM/1D-CNN models (`src/models/`), Tree-Path Explainability (`explainability.py`), Mann-Kendall & Sequential $UF_k/UB_k$ trends (`trend_detector.py`) |
| **Abdul** | Interactive Streamlit app (`app.py`, `dashboard/pages/01..05`), Plotly viewers (`dashboard/components/`), Prediction History & Markdown/CSV Report Export (`report_exporter.py`), AppTest UI QA |

For mentor presentation talking points and GitHub push steps, see [`MID_REVIEW_GUIDE.md`](MID_REVIEW_GUIDE.md).
