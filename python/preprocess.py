"""
Preprocessing Module
Load, align, and prepare raster data from GEE exports
"""

import rasterio
import numpy as np
from rasterio.enums import Resampling
from rasterio.plot import show
import matplotlib.pyplot as plt
from config import FILES, MAPS_DIR
import os

class RasterPreprocessor:
    def __init__(self):
        self.data = {}
        self.metadata = {}
        
    def load_raster(self, name, filepath):
        """Load a GeoTIFF from GEE export"""
        try:
            with rasterio.open(filepath) as src:
                self.data[name] = src.read(1)
                self.metadata[name] = src.meta.copy()
                print(f"[OK] Loaded {name}: shape={self.data[name].shape}, dtype={self.data[name].dtype}")
        except FileNotFoundError:
            print(f"✗ File not found: {filepath}")
            return False
        return True
    
    def align_rasters(self, reference_shape):
        """Align all rasters to a reference shape"""
        for name in self.data:
            if self.data[name].shape != reference_shape:
                # Resample to reference shape
                old_shape = self.data[name].shape
                self.data[name] = self.resample_to_shape(
                    self.data[name], old_shape, reference_shape
                )
                print(f"[..] Resampled {name}: {old_shape} -> {reference_shape}")
        return True
    
    @staticmethod
    def resample_to_shape(arr, old_shape, new_shape):
        """Simple bilinear resampling"""
        from scipy.ndimage import zoom
        zoom_factors = (new_shape[0] / old_shape[0], new_shape[1] / old_shape[1])
        return zoom(arr, zoom_factors, order=1)
    
    def handle_nodata(self, name, nodata_value=-9999):
        """Replace nodata values with np.nan"""
        self.data[name] = np.where(
            self.data[name] == nodata_value,
            np.nan,
            self.data[name]
        )
        print(f"[..] Handled nodata for {name}")
    
    def normalize(self, name, vmin=None, vmax=None):
        """Normalize data to [0, 1]"""
        data = self.data[name].copy()
        data = np.nanmean([data]) if data.size == 0 else data
        
        if vmin is None:
            vmin = np.nanmin(data)
        if vmax is None:
            vmax = np.nanmax(data)
        
        self.data[name] = (data - vmin) / (vmax - vmin + 1e-8)
        print(f"[..] Normalized {name}: [{vmin}, {vmax}] -> [0, 1]")
    
    def fill_nans(self, name, method='mean'):
        """Fill NaN values"""
        if method == 'mean':
            fill_value = np.nanmean(self.data[name])
        elif method == 'median':
            fill_value = np.nanmedian(self.data[name])
        else:
            fill_value = 0
        
        self.data[name] = np.nan_to_num(self.data[name], nan=fill_value)
        print(f"[..] Filled NaNs in {name} with {method} value")
    
    def get_data(self, name):
        """Retrieve processed data"""
        return self.data.get(name, None)
    
    def get_all_data(self):
        """Return all data as dict"""
        return self.data.copy()
    
    def save_raster(self, name, output_path):
        """Save processed raster"""
        if name not in self.data:
            print(f"✗ Data {name} not found")
            return False
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        meta = self.metadata.get(name, {
            'driver': 'GTiff',
            'dtype': 'float32',
            'width': self.data[name].shape[1],
            'height': self.data[name].shape[0],
            'count': 1
        })
        meta['dtype'] = rasterio.float32
        
        with rasterio.open(output_path, 'w', **meta) as dst:
            dst.write(self.data[name].astype(rasterio.float32), 1)
        
        print(f"[OK] Saved {name} to {output_path}")
        return True
    
    def visualize(self, name, title=None, vmin=None, vmax=None, cmap='viridis'):
        """Quick visualization"""
        if name not in self.data:
            print(f"✗ Data {name} not found")
            return
        
        plt.figure(figsize=(12, 8))
        plt.imshow(self.data[name], cmap=cmap, vmin=vmin, vmax=vmax)
        plt.colorbar(label=name)
        plt.title(title or name)
        plt.tight_layout()
        return plt
    
    def get_statistics(self, name):
        """Print statistics for a layer"""
        data = self.data.get(name)
        if data is None:
            print(f"✗ Data {name} not found")
            return
        
        print(f"\n{'='*40}")
        print(f"Statistics for: {name}")
        print(f"{'='*40}")
        print(f"Shape:        {data.shape}")
        print(f"Min:          {np.nanmin(data):.2f}")
        print(f"Max:          {np.nanmax(data):.2f}")
        print(f"Mean:         {np.nanmean(data):.2f}")
        print(f"Median:       {np.nanmedian(data):.2f}")
        print(f"Std Dev:      {np.nanstd(data):.2f}")
        print(f"NaN Count:    {np.isnan(data).sum()}")
        print(f"{'='*40}\n")


def load_all_data():
    """Convenience function to load all GEE exported data"""
    proc = RasterPreprocessor()
    
    keys_to_load = ['ndvi', 'et', 'rainfall', 'infiltration', 'recharge_potential']
    
    for key in keys_to_load:
        if key in FILES:
            proc.load_raster(key, FILES[key])
    
    return proc


if __name__ == "__main__":
    print("Preprocessing Module - For use in main pipeline")
