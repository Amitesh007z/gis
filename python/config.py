"""
Main Configuration
Study Area: Punjab, India
Coordinates: [73.8, 29.5, 76.5, 32.5]
Year: 2023
"""

# ============ PATHS ============
DATA_DIR = './data/'
OUTPUT_DIR = './outputs/'
MAPS_DIR = './outputs/maps/'
RESULTS_DIR = './outputs/results/'

# ============ STUDY AREA ============
BOUNDS = {
    'west': 73.8,
    'south': 29.5,
    'east': 76.5,
    'north': 32.5
}

CRS = 'EPSG:4326'

# ============ DATA FILES (from GEE exports) ============
FILES = {
    'ndvi': DATA_DIR + 'Punjab_NDVI_2023.tif',
    'crop_intensity': DATA_DIR + 'Punjab_CropIntensity_2023.tif',
    'et': DATA_DIR + 'Punjab_ET_Annual_2023.tif',
    'rainfall': DATA_DIR + 'Punjab_Rainfall_Annual_2023.tif',
    'elevation': DATA_DIR + 'Punjab_DEM_2023.tif',
    'slope': DATA_DIR + 'Punjab_Slope_2023.tif',
    'infiltration': DATA_DIR + 'Punjab_InfiltrationFactor_2023.tif',
    'recharge_potential': DATA_DIR + 'Punjab_RechargePotential_2023.tif',
    'soil_class': DATA_DIR + 'Punjab_SoilClass_2023.tif'
}

# ============ WATER BALANCE PARAMETERS ============
# Infiltration factors by soil type
INFILTRATION_FACTORS = {
    1: 0.40,  # Sand
    2: 0.35,  # Loamy Sand
    3: 0.30,  # Sandy Loam
    4: 0.25,  # Loam
    5: 0.20,  # Silt Loam
    6: 0.15,  # Silt
    7: 0.15,  # Sandy Clay Loam
    8: 0.12,  # Clay Loam
    9: 0.08   # Clay
}

# Crop water demand factor (multiplier for ET)
CROP_DEMAND_FACTOR = 1.0  # 100% of ET for crops

# ============ CLASSIFICATION THRESHOLDS ============
# Water deficit thresholds (mm/year)
DEFICIT_THRESHOLDS = {
    'safe': 0,           # deficit <= 0
    'moderate': 200,     # 0 < deficit <= 200
    'high': 500,         # 200 < deficit <= 500
    'critical': float('inf')  # deficit > 500
}

CLASS_LABELS = {
    0: 'Safe',
    1: 'Moderate Stress',
    2: 'High Stress',
    3: 'Critical Stress'
}

# ============ ML MODEL PARAMETERS ============
RANDOM_FOREST_PARAMS = {
    'n_estimators': 100,
    'max_depth': 20,
    'min_samples_split': 5,
    'min_samples_leaf': 2,
    'random_state': 42
}

XGBOOST_PARAMS = {
    'n_estimators': 100,
    'max_depth': 6,
    'learning_rate': 0.1,
    'random_state': 42
}

# ============ EXPORT PARAMETERS ============
EXPORT_CRS = 'EPSG:32643'  # UTM Zone 43N for Punjab
EXPORT_RESOLUTION = 100    # meters

# ============ VISUALIZATION ============
DISPLAY_PARAMS = {
    'ndvi': {'vmin': -1, 'vmax': 1, 'cmap': 'RdYlGn'},
    'et': {'vmin': 0, 'vmax': 2000, 'cmap': 'Blues'},
    'rainfall': {'vmin': 200, 'vmax': 1500, 'cmap': 'YlGnBu'},
    'recharge': {'vmin': 0, 'vmax': 400, 'cmap': 'Greens'},
    'deficit': {'vmin': -500, 'vmax': 800, 'cmap': 'RdYlGn_r'},
    'stress': {'vmin': 0, 'vmax': 3, 'cmap': 'RdYlGn_r'}
}
