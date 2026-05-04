from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

from dem_tools import Raster


@dataclass(frozen=True)
class OverlayResult:
    gwpi: Raster
    classes: Raster
    class_labels: List[str]
    used_weights: Dict[str, float]


def renormalize_weights(weights: Dict[str, float], available: List[str]) -> Dict[str, float]:
    w = {k: float(v) for k, v in weights.items() if k in available and float(v) > 0}
    s = sum(w.values())
    if s <= 0:
        raise ValueError("No positive weights for available layers.")
    return {k: v / s for k, v in w.items()}


def weighted_overlay(layers01: Dict[str, Raster], weights: Dict[str, float]) -> Tuple[Raster, Dict[str, float]]:
    keys = list(layers01.keys())
    used = renormalize_weights(weights, keys)

    ref = next(iter(layers01.values()))
    out = np.zeros(ref.data.shape, dtype=np.float32)
    valid = np.ones(ref.data.shape, dtype=bool)

    for k, r in layers01.items():
        x = r.data.astype(np.float32, copy=False)
        valid &= np.isfinite(x)
        out += used.get(k, 0.0) * np.nan_to_num(x, nan=0.0)

    out = np.where(valid, out, np.nan).astype(np.float32)
    return Raster(out, ref.profile.copy()), used


def classify_quantiles(gwpi: Raster, labels: List[str]) -> Raster:
    """
    Quantile classification into len(labels) classes.
    Returns uint8 raster with values 0..(n-1).
    """
    x = gwpi.data.astype(np.float32, copy=False)
    x = np.where(np.isfinite(x), x, np.nan)
    n = len(labels)
    if n < 2:
        raise ValueError("Need at least 2 class labels.")

    qs = [i / n for i in range(1, n)]
    cuts = [np.nanquantile(x, q) for q in qs]
    classes = np.zeros(x.shape, dtype=np.uint8)
    for i, c in enumerate(cuts, start=1):
        classes[x >= c] = i
    classes = np.where(np.isfinite(x), classes, 255).astype(np.uint8)  # 255 as nodata
    prof = gwpi.profile.copy()
    prof["dtype"] = "uint8"
    prof["nodata"] = 255
    return Raster(classes, prof)


def build_overlay_result(
    gwpi: Raster,
    classes: Raster,
    class_labels: List[str],
    used_weights: Dict[str, float],
) -> OverlayResult:
    return OverlayResult(gwpi=gwpi, classes=classes, class_labels=class_labels, used_weights=used_weights)

