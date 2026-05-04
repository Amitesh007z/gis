from __future__ import annotations

import numpy as np

from dem_tools import Raster


def compute_twi_spi(flow_acc: Raster, slope_deg: Raster, eps: float = 1e-6) -> tuple[Raster, Raster]:
    """
    TWI = ln(A / tan(slope))
    SPI = ln(A * tan(slope))

    Where:
      A = flow accumulation (unitless pixel count here)
      slope in radians
    """
    A = flow_acc.data.astype(np.float32, copy=False)
    slope = slope_deg.data.astype(np.float32, copy=False)

    A = np.where(np.isfinite(A), A, np.nan)
    slope = np.where(np.isfinite(slope), slope, np.nan)

    slope_rad = np.radians(slope)
    tan_slope = np.tan(slope_rad)
    tan_slope = np.where(np.isfinite(tan_slope), tan_slope, np.nan)
    tan_slope = np.maximum(tan_slope, eps)

    A_pos = np.maximum(A, 1.0)  # avoid log(0) and negative

    twi = np.log(A_pos / tan_slope)
    spi = np.log(A_pos * tan_slope)

    twi_r = Raster(twi.astype(np.float32), flow_acc.profile.copy())
    spi_r = Raster(spi.astype(np.float32), flow_acc.profile.copy())
    return twi_r, spi_r

