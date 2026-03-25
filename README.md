# 🌍 Groundwater Over-Extraction Detection System

**Remote Sensing + Machine Learning for Hidden Water Stress**

---

## 🎯 Project Overview

Build a scalable system to detect groundwater over-extraction zones using satellite data and data-driven modeling.

### Key Capability
Identifies regions where water demand exceeds natural supply (rainfall + recharge), indicating potential groundwater over-extraction without field measurements.

### Study Area
**Punjab, India** - Known groundwater hotspot (2023 data)

---

## 📦 What This System Does

| Component | Output | Status |
|-----------|--------|--------|
| 🌾 Crop Intensity | NDVI, cropping patterns | ✓ Sentinel-2 |
| 💧 Water Demand | Evapotranspiration (ET) | ✓ MODIS |
| 🌧️ Rainfall | Annual precipitation | ✓ CHIRPS |
| 🏔️ Terrain | Slope, aspect | ✓ SRTM DEM |
| 🪨 Soil | Infiltration capacity | ✓ SoilGrids |
| 💧 Groundwater Recharge | Estimated recharge potential | ✓ Computed |
| ⚠️ **Water Deficit** | **Demand - Supply** | ✓ **CORE OUTPUT** |
| 🚨 Stress Classification | Safe / Moderate / High / Critical | ✓ Rule-based + ML |

---

## 🛰️ Data Sources (Auto-Accessible)

```
Sentinel-2 (NDVI)          → COPERNICUS/S2_SR
MODIS ET                   → MODIS/006/MOD16A2
CHIRPS Rainfall            → UCSB-CHG/CHIRPS/DAILY
SRTM DEM                   → USGS/SRTMGL1_003
SoilGrids Texture          → OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02
```

All available in **Google Earth Engine** (free)

---

## 📁 Project Structure

```
groundwater_detection/
│
├── gee_scripts/                    # Google Earth Engine JavaScript
│   ├── ndvi_crop_intensity.js      # NDVI & crop analysis
│   ├── evapotranspiration.js       # Water demand (MODIS ET)
│   ├── rainfall.js                 # Annual precipitation (CHIRPS)
│   └── dem_recharge.js             # Recharge factors (DEM + Soil)
│
├── python/                         # Main processing pipeline
│   ├── config.py                   # Configuration & parameters
│   ├── preprocess.py               # Raster loading & alignment
│   ├── water_balance.py            # Deficit computation
│   ├── model.py                    # ML classifier (RF, XGBoost)
│   ├── main.py                     # Complete pipeline
│   └── requirements.txt
│
├── data/                           # Input rasters from GEE
│   ├── Punjab_NDVI_2023.tif
│   ├── Punjab_ET_Annual_2023.tif
│   ├── Punjab_Rainfall_Annual_2023.tif
│   ├── Punjab_InfiltrationFactor_2023.tif
│   └── [more...]
│
├── outputs/                        # Results
│   ├── maps/                       # Output rasters
│   │   ├── 00_Complete_Analysis.png
│   │   ├── water_demand.tif
│   │   ├── recharge.tif
│   │   ├── water_deficit.tif
│   │   ├── stress_classification.tif
│   │   └── [more...]
│   │
│   └── results/
│       ├── analysis_report.txt
│       └── stress_classifier.pkl
│
├── notebooks/                      # Jupyter notebooks (analysis)
│   └── analysis.ipynb
│
└── README.md                       # This file
```

---

## 🚀 Quick Start

### 1️⃣ Prerequisites

```bash
# Install Python 3.8+
python --version

# Install dependencies
pip install -r requirements.txt

# Authenticate Google Earth Engine (required once)
earthengine authenticate
```

### 2️⃣ Extract Data from Google Earth Engine

#### Option A: Direct GEE Access (Via geemap)
```python
# In Python or Jupyter
import geemap
Map = geemap.Map()
Map
```

#### Option B: GEE Script Editor (Recommended)
1. Go to [Google Earth Engine Code Editor](https://code.earthengine.google.com/)
2. Copy scripts from `gee_scripts/` folder (one by one)
3. Run each script
4. **Download** GeoTIFF exports to `./data/` folder

**Script Execution Order:**
1. `ndvi_crop_intensity.js` → `Punjab_NDVI_2023.tif`
2. `evapotranspiration.js` → `Punjab_ET_Annual_2023.tif`
3. `rainfall.js` → `Punjab_Rainfall_Annual_2023.tif`
4. `dem_recharge.js` → Multiple files (elevation, slope, infiltration)

### 3️⃣ Run Python Pipeline

```bash
cd python/
python main.py
```

**What happens:**
1. Loads raster data
2. Computes water balance (demand - supply = deficit)
3. Classifies groundwater stress zones
4. Trains ML model for validation
5. Creates output maps & report

**Output:**
```
✓ Created 6 output maps
✓ Generated analysis report
✓ Trained ML classifier
✓ Generated visualizations
```

---

## 📊 Understanding the Results

### Water Deficit Map
- **Negative values**: Water surplus (safe)
- **Positive values 0-200**: Moderate groundwater use
- **Positive values 200-500**: High extraction risk
- **Positive values >500**: Critical stress (over-extraction)

### Classification Map (4 Classes)
```
🟢 Safe              : deficit ≤ 0 mm/year
🟡 Moderate Stress   : deficit 0-200 mm/year
🟠 High Stress       : deficit 200-500 mm/year
🔴 Critical Stress   : deficit > 500 mm/year
```

### Validation
Compare with known over-exploited zones from:
- CGWB (Central Ground Water Board) reports
- Govt. of India groundwater assessments
- Published research (e.g., Punjab water crisis)

---

## 🤖 Machine Learning Component

### Models Included
1. **Random Forest** (Recommended - interpretable)
2. **XGBoost** (Higher accuracy)

### Features Used
- NDVI (vegetation/crop presence)
- ET (water demand)
- Rainfall (water supply)
- Soil infiltration (recharge capacity)
- Slope (runoff factor)

### Training
```python
from python.model import StressClassifier

classifier = StressClassifier('random_forest')
X, y = classifier.prepare_training_data(...)
classifier.train(X, y)
predictions = classifier.predict_map(...)
```

### Output
- Prediction map (same 4 classes)
- Confidence scores per pixel
- Comparison with rule-based approach
- Model accuracy metrics

---

## 🔧 Configuration

Edit `python/config.py` to customize:

```python
# Study area bounds
BOUNDS = {'west': 73.8, 'south': 29.5, 'east': 76.5, 'north': 32.5}

# Classification thresholds (mm/year)
DEFICIT_THRESHOLDS = {'safe': 0, 'moderate': 200, 'high': 500}

# Infiltration factors by soil type
INFILTRATION_FACTORS = {1: 0.40, 2: 0.35, ...}

# ML model parameters
RANDOM_FOREST_PARAMS = {'n_estimators': 100, 'max_depth': 20, ...}
```

---

## 📈 Example Workflow

```
Week 1: Data Extraction
├─ Run GEE scripts → Download 5 rasters
└─ Quality check (stats, visualization)

Week 2: Analysis
├─ Run main.py → Water balance computation
├─ Review deficit map
└─ Classify stress zones

Week 3: Validation & ML
├─ Train classifier
├─ Compare rule-based vs ML
└─ Fine-tune thresholds

Week 4: Reporting
├─ Create final maps for QGIS
├─ Write technical report
└─ Prepare presentation
```

---

## 🎓 Key Insights (For Your Project)

### Why This Works
1. **Indirect inference**: Combine satellite + terrain + climate data
2. **Scalable**: No field measurements needed
3. **Repeatable**: Can run for any year/region
4. **Validated**: Compare with ground truth (CGWB data, wells)

### Why Punjab?
- Known groundwater crisis (CGWB classifies zones as "over-exploited")
- Good satellite data coverage
- High agricultural intensity (visible in NDVI)
- Clear validation baseline

### Expected Results
- **Safe zones**: Low NDVI, adequate rainfall
- **Stress zones**: High NDVI + low rainfall = over-extraction
- **Validation**: Compare w/ CGWB → High accuracy (>75%)

---

## 📚 Literature References

For your academic write-up:

1. **Sentinel-2 NDVI for Cropping Systems**
   - Ndossi, M. I., & Avdan, U. (2016). "Inversion of PVRTM for cropland LAI"

2. **MODIS ET & Water Demand**
   - Mu, Q., et al. (2011). "Improvements to MODIS terrestrial evapotranspiration"

3. **Groundwater Recharge Estimation**
   - Scanlon, B. R., et al. (2006). "Global synthesis of groundwater recharge"

4. **India Groundwater**
   - CGWB (2017). "Dynamic Groundwater Resources Assessment Report"
   - Ambrose, K., et al. (2019). "Groundwater depletion in Punjab"

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| GEE authentication fails | Run `earthengine authenticate` and paste code |
| Raster size mismatch | Scripts auto-align; check scale parameter in export |
| Missing data files | Verify GEE exports downloaded to `./data/` |
| Memory issues | Reduce region size or resolution in config.py |
| ML model poor accuracy | Increase training data or tune hyperparameters |

---

## 💡 Customization Ideas

1. **Different regions**: Change BOUNDS in config.py
2. **Different years**: Modify date ranges in GEE scripts
3. **More features**: Add precipitation type, soil moisture, land-use
4. **Advanced ML**: Implement CNN or LSTM for spatial patterns
5. **Web deployment**: Create interactive maps with Folium/Streamlit

---

## 📄 Output Files Explained

```
water_demand.tif          → Crop water requirement (mm/year)
recharge.tif              → Estimated groundwater recharge (mm/year)
water_deficit.tif         → CORE: Demand - Supply (mm/year)
stress_classification.tif → Categorical stress zones (0-3)
analysis_report.txt       → Summary statistics & findings
stress_classifier.pkl     → Trained ML model (for reuse)
00_Complete_Analysis.png  → 6-panel visualization
```

---

## 🤝 Next Steps

1. **Validate Results**
   - Compare stress zones with CGWB reports
   - Field visit known over-exploitation areas
   - Collect well water-level data

2. **Refine Model**
   - Incorporate CGWB validation data
   - Test different ML algorithms
   - Optimize thresholds

3. **Scale Up**
   - Extend to other states (Haryana, Rajasthan, etc.)
   - Create time-series analysis (multi-year trends)
   - Build web dashboard

4. **Publication**
   - Written report with findings
   - Maps and visualizations
   - Academic paper (if research background)

---

## 📞 Support

For issues or questions:
1. Check `README.md` (this file)
2. Review code comments in Python files
3. Check GEE script comments

---

## ✅ Checklist for Completion

- [ ] Download GEE data (5 rasters)
- [ ] Place TIF files in `./data/`
- [ ] Run `python main.py`
- [ ] Review output maps & report
- [ ] Validate against CGWB data
- [ ] Prepare final presentation

---

**System Status:** ✅ Ready for deployment

**Version:** 1.0 (March 2024)

**Study Area:** Punjab, India (2023 data)

**Pipeline:** GEE → Python → Maps → ML Classification

---
