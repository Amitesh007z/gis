"""
Main entrypoint - Groundwater Potential Zone Mapping (GPZ)

This replaces the previous "over-extraction detection" pipeline with the new idea:
  Terrain + Hydrology + Soil + Rainfall (+ optional layers) -> GWPI -> 5 classes
"""

from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import GPZ_DIR, GWPI_CLASSES
from gpz_pipeline import run_gpz


def _save_quicklook(classes_uint8: np.ndarray, out_png: str) -> None:
    # classes are 0..4, nodata=255
    n = len(GWPI_CLASSES)
    cmap = plt.get_cmap("YlGnBu", n)

    plt.figure(figsize=(10, 8))
    m = np.ma.masked_where(classes_uint8 == 255, classes_uint8)
    im = plt.imshow(m, cmap=cmap, vmin=0, vmax=n - 1)
    cbar = plt.colorbar(im, ticks=list(range(n)))
    cbar.set_ticklabels(GWPI_CLASSES)
    plt.title("Groundwater Potential Zones (GWPI classes)")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(out_png, dpi=250, bbox_inches="tight")
    plt.close()


def _save_dashboard(out, out_png: str) -> None:
    """
    Save a single composite image showing key inputs + intermediate layers + outputs.
    """
    layers = out.layers_raw

    def _maybe(key: str):
        return layers.get(key)

    def _panel(ax, title: str, arr: np.ndarray, cmap: str = "viridis", vmin=None, vmax=None, is_class=False):
        a = arr.astype(np.float32, copy=False)
        a = np.where(np.isfinite(a), a, np.nan)
        if is_class:
            m = np.ma.masked_where(arr == 255, arr)
            im = ax.imshow(m, cmap=plt.get_cmap("YlGnBu", len(GWPI_CLASSES)), vmin=0, vmax=len(GWPI_CLASSES) - 1)
        else:
            im = ax.imshow(a, cmap=cmap, vmin=vmin, vmax=vmax)
        ax.set_title(title, fontsize=10)
        ax.axis("off")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.02)

    # Build panel list (only include if layer exists)
    panels = []

    # Terrain / hydrology
    if _maybe("dem_filled") is not None:
        panels.append(("Filled DEM (m)", _maybe("dem_filled").data, "terrain", False))
    if _maybe("slope") is not None:
        panels.append(("Slope (deg)", _maybe("slope").data, "magma", False))
    if _maybe("flow_acc") is not None:
        fa = _maybe("flow_acc").data
        fa_log = np.log1p(np.where(fa > 0, fa, 0))
        panels.append(("Flow Accumulation (log1p)", fa_log, "cubehelix", False))
    if _maybe("dist_stream") is not None:
        panels.append(("Distance to Stream (m)", _maybe("dist_stream").data, "viridis_r", False))

    # Indices
    if _maybe("twi") is not None:
        panels.append(("TWI", _maybe("twi").data, "YlGnBu", False))
    if _maybe("spi") is not None:
        panels.append(("SPI", _maybe("spi").data, "PuBuGn", False))

    # Thematic
    if _maybe("rainfall") is not None:
        panels.append(("Rainfall (annual)", _maybe("rainfall").data, "YlGnBu", False))
    if _maybe("soil") is not None:
        panels.append(("Soil score (0-1)", _maybe("soil").data, "YlOrBr", False))
    if _maybe("recharge_potential") is not None:
        panels.append(("Recharge potential", _maybe("recharge_potential").data, "Greens", False))

    # Outputs
    panels.append(("GWPI (0-1)", out.gwpi.data, "viridis", False))
    panels.append(("GPZ Classes", out.classes.data, "YlGnBu", True))

    # Layout
    n = len(panels)
    cols = 4
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(5.2 * cols, 4.2 * rows))
    axes = np.atleast_2d(axes)

    for i, (title, arr, cmap, is_class) in enumerate(panels):
        r = i // cols
        c = i % cols
        ax = axes[r, c]
        if is_class:
            _panel(ax, title, arr.astype(np.uint8), cmap=cmap, is_class=True)
        else:
            # robust stretch for continuous rasters
            finite = np.isfinite(arr)
            if finite.any():
                vmin, vmax = np.nanpercentile(arr[finite], [2, 98])
            else:
                vmin, vmax = None, None
            _panel(ax, title, arr, cmap=cmap, vmin=vmin, vmax=vmax, is_class=False)

    # Hide unused axes
    for j in range(n, rows * cols):
        r = j // cols
        c = j % cols
        axes[r, c].axis("off")

    fig.suptitle("GPZ Dashboard (Inputs / Indices / Outputs)", fontsize=14, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.97])
    plt.savefig(out_png, dpi=250, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    print("=" * 70)
    print("GROUNDWATER POTENTIAL ZONE MAPPING (GPZ) - GWPI")
    print("=" * 70)

    out = run_gpz()

    os.makedirs(GPZ_DIR, exist_ok=True)
    quicklook = os.path.join(GPZ_DIR, "gwpi_class_quicklook.png")
    _save_quicklook(out.classes.data, quicklook)

    dashboard = os.path.join(GPZ_DIR, "gpz_dashboard.png")
    _save_dashboard(out, dashboard)

    print("\n[OK] GPZ pipeline complete")
    print(f"  Output folder: {os.path.abspath(GPZ_DIR)}")
    print("  Main outputs:")
    print(f"    - {os.path.join(os.path.abspath(GPZ_DIR), 'gwpi.tif')}")
    print(f"    - {os.path.join(os.path.abspath(GPZ_DIR), 'gwpi_class.tif')}")
    print(f"    - {quicklook}")
    print(f"    - {dashboard}")
    print("\nUsed weights (auto-renormalized to available layers):")
    for k, v in sorted(out.used_weights.items(), key=lambda kv: kv[0]):
        print(f"  - {k:16s}: {v:.4f}")


if __name__ == "__main__":
    main()
