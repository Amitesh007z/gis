"""
Configuration for Groundwater Potential Zone Mapping (GPZ)

Objective:
  Compute Groundwater Potential Index (GWPI) using multi-factor overlay:
    Terrain + Hydrology + Soil + Rainfall (+ optional layers) -> GWPI
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


# ============ PATHS (absolute, robust to running from any working directory) ============
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = str(BASE_DIR / "data")
OUTPUT_DIR = str(BASE_DIR / "outputs")
GPZ_DIR = str(BASE_DIR / "outputs" / "gpz")


# ============ INPUT DATA (real rasters already in this repo) ============
# NOTE: Layers are expected to be GeoTIFFs. The pipeline will:
# - align/resample everything to the DEM grid
# - derive missing layers (flow accumulation, TWI, SPI, distance-to-streams, etc.)
FILES = {
    "dem": str(Path(DATA_DIR) / "TamilNadu_DEM_2023.tif"),
    "slope": str(Path(DATA_DIR) / "TamilNadu_Slope_2023.tif"),  # optional; can be derived from DEM
    "rainfall": str(Path(DATA_DIR) / "TamilNadu_Rainfall_Annual_2023.tif"),
    "soil_class": str(Path(DATA_DIR) / "TamilNadu_SoilClass_2023.tif"),
    # Optional (if present, can be incorporated as an additional positive factor)
    "recharge_potential": str(Path(DATA_DIR) / "TamilNadu_RechargePotential_2023.tif"),
}


# ============ GWPI DEFAULT WEIGHTS (auto-renormalized to available layers) ============
# These match your suggested weighting pattern; layers not available are skipped and
# remaining weights are re-scaled to sum to 1.
GWPI_WEIGHTS = {
    "twi": 0.15,
    "slope": 0.10,
    "soil": 0.10,
    "lulc": 0.10,  # optional (not in repo by default)
    "rainfall": 0.15,
    "flow_acc": 0.10,
    "geology": 0.10,  # optional
    "dist_stream": 0.10,
    "dist_lineament": 0.10,  # optional
    # Optional positive factor from your existing data exports
    "recharge_potential": 0.0,
}


# ============ LAYER SEMANTICS (whether higher is better for groundwater potential) ============
LAYER_DIRECTION = {
    "twi": "high_good",
    "flow_acc": "high_good",
    "rainfall": "high_good",
    "soil": "high_good",  # after soil class is converted to permeability score
    "slope": "low_good",
    "dist_stream": "low_good",
    "dist_lineament": "low_good",
    "lulc": "high_good",  # if added
    "geology": "high_good",  # if added
    "recharge_potential": "high_good",
}


# ============ HYDROLOGY PARAMETERS ============
# Stream extraction threshold from flow accumulation:
# - If <= 1: treated as a percentile (e.g., 0.98 means top 2% accum pixels become streams)
# - If > 1: treated as a pixel-count threshold
STREAM_THRESHOLD = 0.98


# ============ SOIL CLASS -> SCORE ============
# Your exported SoilClass is categorical; we map it to an infiltration/permeability score.
# If you know the exact class meanings, adjust these scores accordingly.
SOIL_CLASS_SCORE = {
    1: 0.90,
    2: 0.80,
    3: 0.70,
    4: 0.60,
    5: 0.50,
    6: 0.40,
    7: 0.35,
    8: 0.25,
    9: 0.15,
}


# ============ OUTPUT CLASSES ============
GWPI_CLASSES = ["Very Low", "Low", "Moderate", "High", "Very High"]


@dataclass(frozen=True)
class RunConfig:
    stream_threshold: float = STREAM_THRESHOLD
