from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, Optional

import numpy as np
import time

from config import FILES, GPZ_DIR, GWPI_CLASSES, GWPI_WEIGHTS, LAYER_DIRECTION, SOIL_CLASS_SCORE
from dem_tools import Raster, align_to_reference, read_raster, slope_aspect_from_dem, curvature_from_dem, write_raster
from hydrology import distance_to_mask, extract_stream_mask, process_dem_from_path
from indices import compute_twi_spi
from normalization import invert01, minmax
from overlay import build_overlay_result, classify_quantiles, weighted_overlay


@dataclass(frozen=True)
class GPZOutputs:
    layers_raw: Dict[str, Raster]
    layers01: Dict[str, Raster]
    gwpi: Raster
    classes: Raster
    used_weights: Dict[str, float]


def _soil_to_score(soil_class: Raster) -> Raster:
    s = soil_class.data
    out = np.full(s.shape, np.nan, dtype=np.float32)
    for cls, score in SOIL_CLASS_SCORE.items():
        out[s == cls] = float(score)
    prof = soil_class.profile.copy()
    prof["dtype"] = "float32"
    return Raster(out, prof)


def run_gpz(stream_threshold: float = 0.98) -> GPZOutputs:
    os.makedirs(GPZ_DIR, exist_ok=True)

    # 1) Load DEM as reference grid
    dem_path = FILES["dem"]
    t0 = time.time()
    print(f"[GPZ] Loading DEM: {dem_path}", flush=True)
    dem = read_raster(dem_path)
    print(f"[GPZ] DEM loaded: shape={dem.data.shape} crs={dem.profile.get('crs')}", flush=True)

    # 2) Hydrology from DEM
    print("[GPZ] Hydrology: fill depressions -> flowdir -> flow accumulation ...", flush=True)
    hydro = process_dem_from_path(dem_path)
    print(f"[GPZ] Hydrology done: flow_acc shape={hydro.flow_acc.data.shape}", flush=True)
    slope_der, _aspect = slope_aspect_from_dem(hydro.filled_dem)
    curvature = curvature_from_dem(hydro.filled_dem)

    # 3) Indices
    print("[GPZ] Computing indices: TWI, SPI ...", flush=True)
    twi, spi = compute_twi_spi(hydro.flow_acc, slope_der)
    print("[GPZ] Indices done.", flush=True)

    # 4) Streams + distance-to-streams
    print("[GPZ] Deriving streams + distance-to-stream ...", flush=True)
    stream_mask = extract_stream_mask(hydro.flow_acc, threshold=stream_threshold)
    dist_stream = distance_to_mask(stream_mask, dem)
    print("[GPZ] Distance-to-stream done.", flush=True)

    # 5) Load other real layers and align to DEM
    print("[GPZ] Loading/aligning other layers (rainfall, soil, recharge_potential if present) ...", flush=True)
    layers_raw: Dict[str, Raster] = {
        "dem_filled": hydro.filled_dem,
        "flow_dir": hydro.flow_dir,
        "flow_acc": hydro.flow_acc,
        "slope": slope_der,
        "curvature": curvature,
        "twi": twi,
        "spi": spi,
        "dist_stream": dist_stream,
    }

    if "rainfall" in FILES and os.path.exists(FILES["rainfall"]):
        rainfall = align_to_reference(read_raster(FILES["rainfall"]), dem)
        layers_raw["rainfall"] = rainfall

    if "soil_class" in FILES and os.path.exists(FILES["soil_class"]):
        soil_class = align_to_reference(read_raster(FILES["soil_class"]), dem)
        layers_raw["soil_class"] = soil_class
        layers_raw["soil"] = _soil_to_score(soil_class)

    if "recharge_potential" in FILES and os.path.exists(FILES["recharge_potential"]):
        rp = align_to_reference(read_raster(FILES["recharge_potential"]), dem)
        layers_raw["recharge_potential"] = rp

    # 6) Normalize to [0,1] with direction handling
    print("[GPZ] Normalizing layers to [0,1] ...", flush=True)
    layers01: Dict[str, Raster] = {}
    for k, r in layers_raw.items():
        if k not in LAYER_DIRECTION:
            continue
        n = minmax(r, clip_percentiles=(2.0, 98.0))
        if LAYER_DIRECTION[k] == "low_good":
            n = invert01(n)
        layers01[k] = n

    # 7) Weighted overlay -> GWPI
    print("[GPZ] Weighted overlay -> GWPI ...", flush=True)
    gwpi, used_weights = weighted_overlay(layers01, GWPI_WEIGHTS)
    print("[GPZ] GWPI computed.", flush=True)

    # 8) Classification into 5 classes
    print("[GPZ] Classifying GWPI into 5 classes (quantiles) ...", flush=True)
    classes = classify_quantiles(gwpi, GWPI_CLASSES)
    print("[GPZ] Classification done.", flush=True)

    # 9) Persist key rasters
    print(f"[GPZ] Writing outputs to: {GPZ_DIR}", flush=True)
    write_raster(os.path.join(GPZ_DIR, "gwpi.tif"), gwpi, dtype="float32", nodata=np.nan)
    write_raster(os.path.join(GPZ_DIR, "gwpi_class.tif"), classes, dtype="uint8", nodata=255)
    write_raster(os.path.join(GPZ_DIR, "twi.tif"), layers_raw["twi"], dtype="float32", nodata=np.nan)
    write_raster(os.path.join(GPZ_DIR, "spi.tif"), layers_raw["spi"], dtype="float32", nodata=np.nan)
    write_raster(os.path.join(GPZ_DIR, "flow_acc.tif"), layers_raw["flow_acc"], dtype="float32", nodata=np.nan)
    write_raster(os.path.join(GPZ_DIR, "dist_stream.tif"), layers_raw["dist_stream"], dtype="float32", nodata=np.nan)
    print(f"[GPZ] Done in {time.time() - t0:.1f}s", flush=True)

    return GPZOutputs(
        layers_raw=layers_raw,
        layers01=layers01,
        gwpi=gwpi,
        classes=classes,
        used_weights=used_weights,
    )

