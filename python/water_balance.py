"""
Water Balance Model
Compute: Deficit = Water Demand - (Rainfall + Recharge)
"""

import numpy as np
import rasterio
import os
from config import (
    MAPS_DIR, CROP_DEMAND_FACTOR, INFILTRATION_FACTORS,
    DEFICIT_THRESHOLDS, CLASS_LABELS
)

class WaterBalanceModel:
    def __init__(self):
        self.layers = {}
        self.results = {}
    
    def set_layer(self, name, data):
        """Set input layer"""
        self.layers[name] = data
    
    def compute_crop_water_demand(self, et_layer, ndvi_layer=None):
        """
        Compute crop water demand
        demand = ET * crop_factor (NDVI-based)
        """
        if ndvi_layer is not None:
            # Scale ET by NDVI (higher NDVI = higher demand)
            crop_factor = np.clip(ndvi_layer, 0, 1)
            demand = et_layer * crop_factor * CROP_DEMAND_FACTOR
        else:
            # Use full ET as baseline
            demand = et_layer * CROP_DEMAND_FACTOR
        
        self.results['water_demand'] = demand
        print(f"[OK] Computed water demand")
        print(f"  Range: {np.nanmin(demand):.2f} - {np.nanmax(demand):.2f} mm/year")
        return demand
    
    def compute_groundwater_recharge(self, rainfall_layer, infiltration_layer, slope_layer=None):
        """
        Compute groundwater recharge
        recharge = rainfall * infiltration_factor * slope_factor
        """
        recharge = rainfall_layer * infiltration_layer
        
        if slope_layer is not None:
            # Slope factor: reduce recharge on steep slopes
            slope_factor = np.where(slope_layer < 5, 1.0,
                         np.where(slope_layer < 10, 0.8, 0.5))
            recharge = recharge * slope_factor
        
        self.results['recharge'] = recharge
        print(f"[OK] Computed groundwater recharge")
        print(f"  Range: {np.nanmin(recharge):.2f} - {np.nanmax(recharge):.2f} mm/year")
        return recharge
    
    def compute_water_deficit(self, demand, rainfall, recharge):
        """
        Core computation: Water Deficit
        deficit = demand - (rainfall + recharge)
        
        Positive deficit = groundwater over-extraction
        Negative deficit = water surplus
        """
        total_water_supply = rainfall + recharge
        deficit = demand - total_water_supply
        
        self.results['water_deficit'] = deficit
        
        print(f"[OK] Computed water deficit")
        print(f"  Range: {np.nanmin(deficit):.2f} - {np.nanmax(deficit):.2f} mm/year")
        print(f"\n  Interpretation:")
        print(f"    Deficit > 0  = Over-extraction likely")
        print(f"    Deficit <= 0 = Safe/Surplus")
        
        return deficit
    
    def classify_stress(self, deficit_layer):
        """
        Classify groundwater stress into categories
        0 = Safe
        1 = Moderate Stress
        2 = High Stress
        3 = Critical Stress
        """
        classification = np.zeros_like(deficit_layer, dtype=np.uint8)
        
        # Apply thresholds
        classification[deficit_layer <= DEFICIT_THRESHOLDS['safe']] = 0
        classification[(deficit_layer > DEFICIT_THRESHOLDS['safe']) & 
                      (deficit_layer <= DEFICIT_THRESHOLDS['moderate'])] = 1
        classification[(deficit_layer > DEFICIT_THRESHOLDS['moderate']) & 
                      (deficit_layer <= DEFICIT_THRESHOLDS['high'])] = 2
        classification[deficit_layer > DEFICIT_THRESHOLDS['high']] = 3
        
        self.results['stress_classification'] = classification
        
        # Statistics
        unique, counts = np.unique(classification, return_counts=True)
        print(f"[OK] Classified stress zones")
        for cls, count in zip(unique, counts):
            pct = (count / classification.size) * 100
            print(f"  {CLASS_LABELS[cls]:20s}: {count:10d} pixels ({pct:5.2f}%)")
        
        return classification
    
    def compute_full_pipeline(self, et, rainfall, ndvi, infiltration, slope=None):
        """
        Execute complete water balance pipeline
        """
        print("\n" + "="*50)
        print("WATER BALANCE MODEL - COMPLETE PIPELINE")
        print("="*50)
        
        # Step 1: Water demand
        demand = self.compute_crop_water_demand(et, ndvi)
        
        # Step 2: Groundwater recharge
        recharge = self.compute_groundwater_recharge(rainfall, infiltration, slope)
        
        # Step 3: Water deficit
        deficit = self.compute_water_deficit(demand, rainfall, recharge)
        
        # Step 4: Classification
        classification = self.classify_stress(deficit)
        
        print("="*50 + "\n")
        
        return {
            'demand': demand,
            'recharge': recharge,
            'deficit': deficit,
            'classification': classification
        }
    
    def get_result(self, name):
        """Get computed result"""
        return self.results.get(name)
    
    def export_results(self, metadata):
        """Export all results as GeoTIFF"""
        for name, data in self.results.items():
            # Update metadata for output
            out_meta = metadata.copy()
            out_meta['dtype'] = rasterio.float32
            
            output_path = os.path.join(MAPS_DIR, f'{name}.tif')
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with rasterio.open(output_path, 'w', **out_meta) as dst:
                dst.write(data.astype(rasterio.float32), 1)
            
            print(f"[OK] Exported: {output_path}")
    
    def print_summary(self):
        """Print summary statistics"""
        print("\n" + "="*50)
        print("WATER BALANCE SUMMARY")
        print("="*50)
        
        for key, data in self.results.items():
            if data is not None:
                print(f"\n{key.upper().replace('_', ' ')}")
                print(f"  Min:    {np.nanmin(data):10.2f}")
                print(f"  Max:    {np.nanmax(data):10.2f}")
                print(f"  Mean:   {np.nanmean(data):10.2f}")
                print(f"  Median: {np.nanmedian(data):10.2f}")
        
        print("\n" + "="*50 + "\n")


if __name__ == "__main__":
    print("Water Balance Model - For use in main pipeline")
