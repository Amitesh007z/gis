# 📥 Google Earth Engine Data Export Guide

## Quick Overview

This project uses **5 datasets** from Google Earth Engine:
1. NDVI (Vegetation) - Sentinel-2
2. Evapotranspiration (Water Demand) - MODIS
3. Rainfall - CHIRPS
4. DEM (Terrain) - SRTM
5. Soil (Infiltration) - SoilGrids/OpenLandMap

All are **free** and **publicly available**.

---

## Step-by-Step Export Process

### Prerequisites
- Google Earth Engine account (free: https://earthengine.google.com/)
- Google Cloud Storage bucket (optional, for large exports)
- Approved GEE access

### 1. NDVI & Crop Intensity

**File:** `gee_scripts/ndvi_crop_intensity.js`

**Steps:**
1. Open: https://code.earthengine.google.com/
2. Create new script → Paste entire file content
3. Click **Run**
4. Go to **Tasks** tab (right panel)
5. Find "Punjab_NDVI_2023" → Click **Run**
6. Select Google Drive → **Start**
7. Monitor progress (email when done)
8. Download from Google Drive to `./data/`

**Output:**
- `Punjab_NDVI_2023.tif` (10m resolution)
- `Punjab_CropIntensity_2023.tif` (10m resolution)

**Approx. Time:** 3-5 minutes

---

### 2. Evapotranspiration (Water Demand)

**File:** `gee_scripts/evapotranspiration.js`

**Steps:** (Same as above)
1. Paste script
2. Run
3. Export task
4. Download

**Output:**
- `Punjab_ET_Annual_2023.tif` (1km resolution)

**Approx. Time:** 2-3 minutes

---

### 3. Rainfall

**File:** `gee_scripts/rainfall.js`

**Steps:** (Same as above)

**Output:**
- `Punjab_Rainfall_Annual_2023.tif` (5km resolution)

**Approx. Time:** 2-3 minutes

---

### 4. DEM & Recharge Factors

**File:** `gee_scripts/dem_recharge.js`

**Steps:** (Same as above)

**Outputs:**
- `Punjab_DEM_2023.tif` (30m resolution)
- `Punjab_Slope_2023.tif` (30m resolution)
- `Punjab_SoilClass_2023.tif` (250m resolution)
- `Punjab_InfiltrationFactor_2023.tif` (250m resolution)
- `Punjab_RechargePotential_2023.tif` (30m resolution)

**Approx. Time:** 5-10 minutes

---

## File Organization

Once downloaded, place all TIF files in `./data/`:

```
data/
├── Punjab_NDVI_2023.tif
├── Punjab_CropIntensity_2023.tif
├── Punjab_ET_Annual_2023.tif
├── Punjab_Rainfall_Annual_2023.tif
├── Punjab_DEM_2023.tif
├── Punjab_Slope_2023.tif
├── Punjab_SoilClass_2023.tif
├── Punjab_InfiltrationFactor_2023.tif
└── Punjab_RechargePotential_2023.tif
```

---

## Troubleshooting GEE Exports

| Problem | Solution |
|---------|----------|
| **Export button grayed out** | Click "Run" script first |
| **Task stuck on "Running"** | Check GEE quota (Tasks → Details) |
| **No Google Drive option** | Authorize GEE to access Drive |
| **File too large** | Reduce region bounds in script (adjust coordinates) |
| **"Rate limit exceeded"** | Wait 60 seconds, retry |

---

## Manual Verification

After downloading, verify file integrity:

```bash
# Check file info
gdalinfo Punjab_NDVI_2023.tif

# Expected output:
# Driver: GTiff/GeoTIFF
# Size: [varying by data]
# CRS: EPSG:4326 (WGS84)
```

---

## Alternative: Using geemap (Python)

If you prefer Python over GEE UI:

```python
import geemap
import ee

# Initialize
ee.Initialize()
Map = geemap.Map()
Map

# Load Sentinel-2 NDVI
s2 = ee.ImageCollection('COPERNICUS/S2_SR').filterBounds(punjab)
ndvi = s2.select(['B8', 'B4']).map(lambda img: 
    img.normalizedDifference().rename('NDVI'))

# Export
geemap.ee_export_image(ndvi.mean(), filename='ndvi.tif', scale=10)
```

---

## Data Attributes

| Dataset | Resolution | Projection | Time Coverage | Size (approx.) |
|---------|------------|-----------|-----------------|---------------|
| Sentinel-2 NDVI | 10m | UTM | All dates | 500MB |
| MODIS ET | 1km | Sinusoidal | Daily | 200MB |
| CHIRPS Rainfall | 5km | Geographic | Daily | 300MB |
| SRTM DEM | 30m | UTM | Static | 100MB |
| SoilGrids | 250m | Geographic | Static | 50MB |

---

## Quality Checks

After exporting, verify:

1. **File size** - Not suspiciously small/large
2. **Projection** - EPSG:4326 or local UTM
3. **Values** - Within expected ranges:
   - NDVI: -1 to 1
   - ET: 0 to 2500 mm/year
   - Rainfall: 200 to 1500 mm/year
4. **No NaN gaps** - Unless expected for cloud cover

```bash
# Quick Python check
import rasterio
import numpy as np

with rasterio.open('Punjab_NDVI_2023.tif') as src:
    data = src.read(1)
    print(f"Min: {np.nanmin(data)}, Max: {np.nanmax(data)}")
    print(f"Nodata: {np.isnan(data).sum()} pixels")
```

---

## Next Step

Once all files are in `./data/`, run:

```bash
cd python/
python main.py
```

---

**Need Help?**
- GEE Docs: https://developers.google.com/earth-engine/guides
- geemap Docs: https://geemap.org/
- GitHub Issues: [Your repo]
