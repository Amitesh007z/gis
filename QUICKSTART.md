# 🚀 QUICK START GUIDE

## Choose Your Path

### 🔵 Path A: Fast Demo (5 minutes)
**For seeing results quickly without GEE data**

```bash
cd python/
python main.py
```

✓ Uses synthetic data
✓ Shows complete pipeline
✓ Generates all output maps
✓ Perfect for understanding workflow

---

### 🟢 Path B: Real Data (30 minutes)
**Using actual satellite data from Google Earth Engine**

#### Step 1: Setup GEE
```bash
pip install earthengine-api
earthengine authenticate
```

#### Step 2: Extract Data
1. Go to: https://code.earthengine.google.com/
2. Create new script
3. Copy-paste from `gee_scripts/ndvi_crop_intensity.js`
4. Click **Run**
5. Click **Tasks** → Download all exports to `./data/`
6. Repeat for other 3 GEE scripts

#### Step 3: Run Pipeline
```bash
cd python/
python main.py
```

Output:
- 6 GeoTIFF rasters
- Analysis maps (PNG)
- ML model (PKL)
- Report (TXT)

---

### 🟣 Path C: Interactive (Jupyter)
**Notebook-based exploration**

```bash
# Install Jupyter
pip install jupyter

# Launch notebook
jupyter notebook notebooks/analysis.ipynb
```

Features:
✓ Cell-by-cell execution
✓ Visualizations inline
✓ Easy parameter tweaking
✓ Step-by-step learning

---

## 📁 Expected File Structure After Completion

```
groundwater_detection/
├── data/                    # [INPUT] From GEE exports
│   ├── Punjab_NDVI_2023.tif
│   ├── Punjab_ET_Annual_2023.tif
│   ├── Punjab_Rainfall_Annual_2023.tif
│   ├── Punjab_Slope_2023.tif
│   └── Punjab_InfiltrationFactor_2023.tif
│
├── outputs/
│   ├── maps/               # [OUTPUT] Generated rasters & maps
│   │   ├── water_demand.tif
│   │   ├── water_deficit.tif
│   │   ├── stress_classification.tif
│   │   └── 00_Complete_Analysis.png
│   │
│   └── results/            # [OUTPUT] Report & model
│       ├── analysis_report.txt
│       └── stress_classifier.pkl
└── [other files...]
```

---

## ⚡ Troubleshooting

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError` | `pip install -r requirements.txt` |
| `earthengine: command not found` | `python -m earthengine authenticate` |
| Memory error | Reduce `shape` in synthetic data or image resolution |
| File not found | Verify GEE exports in `./data/` folder |
| QGIS won't open TIF | Use GDAL to verify: `gdalinfo file.tif` |

---

## 📊 What Each Output Means

| File | What It Shows | Interpretation |
|------|---------------|-----------------|
| `water_demand.tif` | Crop water needs | Higher = more irrigation needed |
| `water_deficit.tif` | Supply - Demand | Red = over-extraction risk |
| `classification.tif` | Stress zones (4 classes) | Green = Safe, Red = Critical |
| `analysis_report.txt` | Summary statistics | Key findings & recommendations |
| `stress_classifier.pkl` | Trained ML model | For reuse/deployment |

---

## 🎯 Your Project Roadmap

```
Week 1: Data
├─ Get GEE account
├─ Run 4 GEE scripts
└─ Download 5 rasters

Week 2: Pipeline
├─ Run main.py
├─ Review outputs
└─ Validate results

Week 3: Analysis
├─ Compare zones with known data
├─ Train & tune ML model
└─ Create final maps

Week 4: Presentation
├─ Write report
├─ Prepare slides
└─ Submit project
```

---

## 💡 Pro Tips

1. **For better results**: Use 2023 data (most recent satellite coverage)
2. **Validation**: Compare output zones with CGWB reports
3. **Tweaking**: Adjust thresholds in `python/config.py`
4. **Visualization**: Open TIF files in QGIS for styling
5. **Workflow**: Start with synthetic data, then use real data

---

**Start here:** `python main.py`
