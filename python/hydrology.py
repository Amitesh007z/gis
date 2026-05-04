from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np
from pysheds.grid import Grid

from dem_tools import Raster, cellsize_from_transform, read_raster


@dataclass(frozen=True)
class HydroOutputs:
    filled_dem: Raster
    flow_dir: Raster
    flow_acc: Raster


def process_dem(dem: Raster) -> HydroOutputs:
    """
    DEM -> Fill sinks/depressions -> Flow direction (D8) -> Flow accumulation.

    Uses `pysheds` which is cross-platform and avoids external binaries.
    """
    raise NotImplementedError(
        "process_dem(Raster) is not supported with pysheds>=0.5; use process_dem_from_path(path)."
    )


def process_dem_from_path(dem_path: str) -> HydroOutputs:
    """
    pysheds>=0.5 API: use `Grid.read_raster`.
    Returns outputs on the same grid as the DEM raster on disk.
    """
    dem = read_raster(dem_path)
    # If the GeoTIFF has no nodata, pysheds will warn and default to 0. That can be fine,
    # but it's noisy in PowerShell. We explicitly pass a nodata value to suppress warning.
    nodata = dem.profile.get("nodata", None)
    if nodata is None:
        nodata = 0

    # Important: initialize Grid using from_raster; otherwise pysheds can return 1x1 outputs
    # for flow direction/accumulation on some datasets.
    grid = Grid.from_raster(dem_path, nodata=nodata)
    dem_grid = grid.read_raster(dem_path, data_name="dem", nodata=nodata)

    filled = grid.fill_depressions(dem_grid)
    filled = grid.resolve_flats(filled)

    fdir = grid.flowdir(filled)
    facc = grid.accumulation(fdir)

    filled_r = Raster(np.asarray(filled, dtype=np.float32), dem.profile.copy())
    fdir_r = Raster(np.asarray(fdir, dtype=np.float32), dem.profile.copy())
    facc_r = Raster(np.asarray(facc, dtype=np.float32), dem.profile.copy())
    return HydroOutputs(filled_dem=filled_r, flow_dir=fdir_r, flow_acc=facc_r)


def extract_stream_mask(flow_acc: Raster, threshold: float) -> np.ndarray:
    """
    Create a binary stream raster from flow accumulation.

    - If threshold <= 1: treat as percentile (e.g., 0.98 => top 2% are streams)
    - If threshold > 1: treat as absolute pixel-count threshold
    """
    acc = flow_acc.data
    acc = np.where(np.isfinite(acc), acc, np.nan)

    if threshold <= 1.0:
        thr_val = np.nanquantile(acc, threshold)
    else:
        thr_val = threshold

    return np.isfinite(acc) & (acc >= thr_val)


def distance_to_mask(mask: np.ndarray, ref: Raster) -> Raster:
    """Euclidean distance (meters) to nearest True pixel in `mask`."""
    from scipy.ndimage import distance_transform_edt

    # distance_transform_edt computes distance to the nearest zero in the input.
    # We want distance to mask==True, so invert.
    inv = ~mask
    xres, yres = cellsize_from_transform(ref.transform)
    dist = distance_transform_edt(inv, sampling=(yres, xres)).astype(np.float32)
    return Raster(dist, ref.profile.copy())

