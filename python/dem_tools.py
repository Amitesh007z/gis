from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject


@dataclass(frozen=True)
class Raster:
    data: np.ndarray  # 2D
    profile: dict

    @property
    def transform(self):
        return self.profile["transform"]

    @property
    def crs(self):
        return self.profile.get("crs")

    @property
    def nodata(self):
        return self.profile.get("nodata", None)


def read_raster(path: str, band: int = 1) -> Raster:
    with rasterio.open(path) as src:
        data = src.read(band).astype(np.float32, copy=False)
        profile = src.profile.copy()
        return Raster(data=data, profile=profile)


def write_raster(path: str, raster: Raster, dtype: str = "float32", nodata: Optional[float] = None) -> None:
    profile = raster.profile.copy()
    profile.update(
        driver="GTiff",
        count=1,
        dtype=dtype,
        compress="deflate",
        tiled=True,
        blockxsize=256,
        blockysize=256,
        BIGTIFF="IF_SAFER",
    )
    if nodata is not None:
        profile["nodata"] = nodata
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(raster.data.astype(dtype, copy=False), 1)


def _as_nodata_mask(arr: np.ndarray, nodata: Optional[float]) -> np.ndarray:
    if nodata is None:
        return np.zeros(arr.shape, dtype=bool)
    # nodata can be nan or a value
    if np.isnan(nodata):
        return np.isnan(arr)
    return arr == nodata


def align_to_reference(
    src: Raster,
    ref: Raster,
    resampling: Resampling = Resampling.bilinear,
) -> Raster:
    """Reproject/resample `src` to match `ref` grid exactly."""
    dst = np.full(ref.data.shape, np.nan, dtype=np.float32)

    src_nodata = src.profile.get("nodata", None)
    dst_nodata = np.nan

    reproject(
        source=src.data,
        destination=dst,
        src_transform=src.transform,
        src_crs=src.crs,
        src_nodata=src_nodata,
        dst_transform=ref.transform,
        dst_crs=ref.crs,
        dst_nodata=dst_nodata,
        resampling=resampling,
    )

    out_profile = ref.profile.copy()
    out_profile["dtype"] = "float32"
    out_profile["nodata"] = np.nan
    return Raster(dst, out_profile)


def cellsize_from_transform(transform) -> Tuple[float, float]:
    # Affine transform: a = pixel width, e = pixel height (negative for north-up)
    xres = float(transform.a)
    yres = float(abs(transform.e))
    return xres, yres


def slope_aspect_from_dem(dem: Raster) -> Tuple[Raster, Raster]:
    """Compute slope (degrees) and aspect (degrees) from DEM using finite differences."""
    z = dem.data.astype(np.float32, copy=False)
    nodata_mask = _as_nodata_mask(z, dem.nodata) | ~np.isfinite(z)
    z = np.where(nodata_mask, np.nan, z)

    xres, yres = cellsize_from_transform(dem.transform)
    dz_dy, dz_dx = np.gradient(z, yres, xres)  # note: numpy returns (row, col)

    slope_rad = np.arctan(np.sqrt(dz_dx**2 + dz_dy**2))
    slope_deg = np.degrees(slope_rad)

    # Aspect: 0..360 degrees, where 0 = north
    aspect_rad = np.arctan2(-dz_dx, dz_dy)
    aspect_deg = (np.degrees(aspect_rad) + 360.0) % 360.0

    slope = Raster(slope_deg.astype(np.float32), dem.profile.copy())
    aspect = Raster(aspect_deg.astype(np.float32), dem.profile.copy())
    return slope, aspect


def curvature_from_dem(dem: Raster) -> Raster:
    """Approximate profile curvature via Laplacian of the DEM (unitless)."""
    z = dem.data.astype(np.float32, copy=False)
    nodata_mask = _as_nodata_mask(z, dem.nodata) | ~np.isfinite(z)
    z = np.where(nodata_mask, np.nan, z)

    xres, yres = cellsize_from_transform(dem.transform)
    dz_dy, dz_dx = np.gradient(z, yres, xres)
    d2z_dy2, _ = np.gradient(dz_dy, yres, xres)
    _, d2z_dx2 = np.gradient(dz_dx, yres, xres)

    lap = d2z_dx2 + d2z_dy2
    return Raster(lap.astype(np.float32), dem.profile.copy())

