from __future__ import annotations

from typing import Optional, Tuple

import numpy as np

from dem_tools import Raster


def minmax(
    r: Raster,
    clip_percentiles: Optional[Tuple[float, float]] = (2.0, 98.0),
    eps: float = 1e-8,
) -> Raster:
    """
    Normalize to [0,1] with optional robust clipping.
    """
    x = r.data.astype(np.float32, copy=False)
    x = np.where(np.isfinite(x), x, np.nan)

    if clip_percentiles is not None:
        lo_p, hi_p = clip_percentiles
        lo = np.nanpercentile(x, lo_p)
        hi = np.nanpercentile(x, hi_p)
        x = np.clip(x, lo, hi)

    vmin = np.nanmin(x)
    vmax = np.nanmax(x)
    y = (x - vmin) / (vmax - vmin + eps)
    y = np.clip(y, 0.0, 1.0)
    return Raster(y.astype(np.float32), r.profile.copy())


def invert01(r: Raster) -> Raster:
    x = r.data.astype(np.float32, copy=False)
    x = np.where(np.isfinite(x), x, np.nan)
    return Raster((1.0 - x).astype(np.float32), r.profile.copy())

