# TerraSpectra Dataset Documentation

## Overview

This document describes the datasets used in the TerraSpectra project for hyperspectral plant disease detection. The project utilizes two primary datasets for developing and validating spectral analysis and machine learning models.

---

## 1. Tomato Bacterial Wilt Hyperspectral Dataset

### Description

A hyperspectral imaging dataset capturing reflectance spectra of tomato plants infected with bacterial wilt disease (*Ralstonia solanacearum*) at five severity levels. The dataset provides both pixel-level spectral signatures (500 randomly sampled pixels per plant) and plant-averaged spectra, enabling both fine-grained and aggregate analysis of disease progression.

### Source & Citation

- **Source**: Mendeley Data
- **URL**: https://data.mendeley.com/datasets/nr4zzj2bpg
- **DOI**: 10.17632/nr4zzj2bpg
- **License**: CC BY 4.0

> **Citation**: Please cite the original dataset authors when using this data in publications. See the dataset DOI page for the canonical citation format.

### Collection Methodology

- **Imaging System**: Hyperspectral camera in the visible to near-infrared (VNIR) range
- **Spectral Range**: ~380–1030 nm (estimated from 180 contiguous bands)
- **Spectral Resolution**: 180 spectral bands
- **Acquisition**: Plants were imaged at various stages of bacterial wilt infection
- **Pixel Sampling**: 500 pixels randomly sampled from each plant's region of interest (ROI)
- **Averaging**: Plant-level average spectrum computed across all ROI pixels

### Severity Level Definitions

| Level | Label | Description | Sample Count |
|-------|-------|-------------|:------------:|
| 0 | Healthy | No visible symptoms of bacterial wilt | 120 |
| 1 | Early Infection | Initial wilting symptoms, minor leaf changes | 68 |
| 2 | Moderate Infection | Moderate wilting, visible leaf discoloration | 39 |
| 3 | Severe Infection | Extensive wilting, significant tissue damage | 33 |
| 4 | Dead/Terminal | Complete wilting, plant death | 33 |

**Total Samples**: 293 plants

### Data Structure

```
tomato_wilt/
└── Tomato bacterial wilt dataset/
    ├── Level0_001/
    │   ├── Level0_001_Ave_spe.mat      # Plant-average spectrum
    │   └── Level0_001_Pixel_spe.mat    # 500 pixel-level spectra
    ├── Level0_002/
    │   ├── Level0_002_Ave_spe.mat
    │   └── Level0_002_Pixel_spe.mat
    ├── ...
    ├── Level1_01/ ... Level1_68/
    ├── Level2_01/ ... Level2_39/
    ├── Level3_01/ ... Level3_33/
    └── Level4_01/ ... Level4_33/
```

### .MAT File Structure

#### Average Spectrum Files (`*_Ave_spe.mat`)

| Property | Value |
|----------|-------|
| **MATLAB Key** | `Average_spe` |
| **Shape** | `(180, 1)` — 180 spectral bands × 1 column |
| **Data Type** | `float64` |
| **Value Range** | 0.0–1.0 (normalized reflectance) |
| **File Size** | ~1,588 bytes (average) |

#### Pixel Spectrum Files (`*_Pixel_spe.mat`)

| Property | Value |
|----------|-------|
| **MATLAB Key** | `pretrain_pixel_ran_500` |
| **Shape** | `(500, 180)` — 500 pixels × 180 spectral bands |
| **Data Type** | `float64` |
| **Value Range** | 0.0–1.0 (normalized reflectance) |
| **File Size** | ~291,933 bytes (average) |

### Loading Example (Python)

```python
import scipy.io as sio
import numpy as np

# Load plant-average spectrum
avg_data = sio.loadmat('Level0_001/Level0_001_Ave_spe.mat')
avg_spectrum = avg_data['Average_spe']  # shape: (180, 1)

# Load pixel-level spectra
pix_data = sio.loadmat('Level0_001/Level0_001_Pixel_spe.mat')
pixel_spectra = pix_data['pretrain_pixel_ran_500']  # shape: (500, 180)
```

---

## 2. Early Monitoring Dataset for Pine Wilt Disease (PWD)

### Description

A comprehensive time-series monitoring dataset for early detection of Pine Wilt Disease (PWD) caused by the pinewood nematode (*Bursaphelenchus xylophilus*). The dataset includes preprocessed spectral reflectance measurements across 11 observation dates, field photographs, and analysis scripts for temporal spectral indices.

### Source & Citation

- **Source**: Mendeley Data / Research Repository
- **License**: CC BY 4.0
- **Monitoring Period**: July 3, 2024 – August 8, 2024

### Collection Methodology

- **Spectral Range**: 350–2500 nm (full VNIR + SWIR range)
- **Spectral Bands**: 2,151 wavelength channels
- **Monitoring Schedule**: 11 observation dates spanning 37 days
- **Experimental Design**: Inoculated pine branches monitored over time
- **Photography**: Dual-view (a/b) field photographs per sample at each date

### Observation Timeline

| Date | Day Index | Notes |
|------|-----------|-------|
| 2024.07.03 | Day 0 (Batch A Day 8, Batch B Day 15) | Baseline/early measurements |
| 2024.07.06 | Day 3 | Early monitoring |
| 2024.07.09 | Day 6 | Early monitoring |
| 2024.07.12 | Day 9 | Early monitoring |
| 2024.07.18 | Day 15 | Mid monitoring |
| 2024.07.21 | Day 18 | Mid monitoring |
| 2024.07.24 | Day 21 | Mid monitoring |
| 2024.07.30 | Day 27 | Late monitoring |
| 2024.08.02 | Day 30 | Late monitoring |
| 2024.08.05 | Day 33 | Late monitoring |
| 2024.08.08 | Day 36 | Final observation |

### Data Structure

```
pine_wilt/
└── Early Monitoring Dataset for Pine Wilt Disease (PW/
    ├── Code/
    │   ├── ATSI_Calculate.py                              # ATSI spectral index computation
    │   ├── Mann-Kendall Abrupt Change Detection.py        # Abrupt change analysis
    │   ├── Mann-Kendall Trend Analysis.py                 # Trend detection
    │   ├── Time Series Analysis of Chromatic Indicators.py
    │   └── Time Series Correlation Analysis.py
    ├── Data/
    │   ├── 接种枝条光谱预处理数据.xlsx   # Preprocessed spectral data (10.3 MB)
    │   ├── ATSI指标计算.opju             # ATSI indicator calculations (OriginPro)
    │   ├── HSV时序分析数据.opju           # HSV time-series analysis (OriginPro)
    │   ├── 松材线虫病早期侵染进程数据.opju  # Early infection progression (OriginPro)
    │   ├── Batch A-实拍数据/             # Field photographs - Batch A
    │   │   ├── 第8天(2024.7.3)/          # Day 8 photos
    │   │   └── 第26天(2024.7.21)/        # Day 26 photos
    │   └── Batch B-实拍数据/             # Field photographs - Batch B
    │       ├── 第15天(2024.7.3)/         # Day 15 photos
    │       └── 第30天(2024.7.18)/        # Day 30 photos
```

### Spectral Data Format (XLSX)

- **File**: `接种枝条光谱预处理数据.xlsx` (Preprocessed inoculated branch spectral data)
- **Sheets**: 11 sheets, one per observation date
- **Rows**: Up to 328 rows per sheet (sample measurements)
- **Columns**: Column A = sample label, Column B = notes/description, Columns C onwards = reflectance values at wavelengths 350–2500 nm
- **Header Row**: Contains date/weather info in cell A1, wavelength values (350, 351, ..., 2500) in header
- **Weather Context**: Each sheet records date, weather conditions, and temperature range

### Analysis Tools Provided

| Script | Purpose |
|--------|---------|
| `ATSI_Calculate.py` | Computes the Adjusted Time-Series Index for spectral change detection |
| `Mann-Kendall Trend Analysis.py` | Statistical trend detection in spectral time series |
| `Mann-Kendall Abrupt Change Detection.py` | Identifies sudden spectral shifts |
| `Time Series Analysis of Chromatic Indicators.py` | HSV/color-based temporal analysis |
| `Time Series Correlation Analysis.py` | Cross-correlation between spectral bands over time |

---

## Dataset Comparison

| Property | Tomato Bacterial Wilt | Pine Wilt Disease |
|----------|----------------------|-------------------|
| **Disease** | Bacterial wilt (*R. solanacearum*) | Pine wilt (*B. xylophilus*) |
| **Plant** | Tomato | Pine |
| **Data Type** | Hyperspectral imaging (.mat) | Spectral reflectance (.xlsx) + Photos (.jpg) |
| **Spectral Range** | ~380–1030 nm (VNIR) | 350–2500 nm (VNIR+SWIR) |
| **Spectral Bands** | 180 | 2,151 |
| **Samples** | 293 plants | ~326 measurements × 11 dates |
| **Severity Levels** | 5 (Level 0–4) | Time-series (progressive) |
| **Spatial Info** | Pixel-level (500 px/plant) | Aggregate spectra |
| **Temporal Info** | Cross-sectional (single time) | Longitudinal (37 days, 11 dates) |
| **Archive Size** | 82 MB | 771 MB |

---

## Data Quality Notes

1. **Tomato Dataset**: Class imbalance exists — Level 0 (healthy) has 120 samples while Levels 3 and 4 have only 33 each. Consider oversampling or class weighting in ML models.
2. **Tomato Dataset**: The 180 bands likely correspond to a VNIR hyperspectral camera; exact wavelength-to-band mapping is not included in the .mat files and may need to be referenced from the original publication.
3. **Pine Wilt Dataset**: Chinese language labels in file/folder names — `示例-嫩` (example-young leaf), `示例-老` (example-old leaf).
4. **Pine Wilt Dataset**: OriginPro (.opju) files require OriginPro software to open; key analysis results should be extracted to open formats.

---

## File Locations

| Item | Path |
|------|------|
| Tomato dataset (raw) | `data/raw/tomato_wilt/Tomato bacterial wilt dataset/` |
| Pine Wilt dataset (raw) | `data/raw/pine_wilt/Early Monitoring Dataset for Pine Wilt Disease (PW/` |
| Dataset manifest | `data/metadata/dataset_manifest.json` |
| This document | `docs/dataset_documentation.md` |

---

*Generated by TerraSpectra Data Pipeline — November 12, 2026*
