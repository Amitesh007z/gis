// ============================================
// DEM & Recharge Potential Factor
// SRTM DEM + Soil Classification
// ============================================

// Define study area (Entire Tamil Nadu, India)
var tamil_nadu = ee.Geometry.Rectangle([75.5, 7.9, 80.6, 13.6]);

// Load SRTM DEM
var dem = ee.Image('USGS/SRTMGL1_003');
var elevation = dem.select('elevation').clip(tamil_nadu);

// Derive slope (in degrees)
var slope = ee.Terrain.slope(dem).clip(tamil_nadu);

// Load soil data (SoilGrids - texture class)
var soil = ee.Image('OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02');
var soilClass = soil.select('b0').clip(tamil_nadu);

// Infiltration factor by soil texture
// 1 = Sand (~0.40), 2 = Loamy sand (~0.35), 3 = Sandy loam (~0.30)
// 4 = Loam (~0.25), 5 = Silt loam (~0.20), 6 = Silt (~0.15)
// 7 = Sandy clay loam (~0.15), 8 = Clay loam (~0.12), 9 = Clay (~0.08)

var infiltrationFactor = soilClass.remap(
  [1, 2, 3, 4, 5, 6, 7, 8, 9],
  [0.40, 0.35, 0.30, 0.25, 0.20, 0.15, 0.15, 0.12, 0.08]
).rename('infiltration_factor');

// Slope factor (reduce recharge on steep slopes)
var slopeFactor = slope.lt(5).multiply(1.0)
  .add(slope.gte(5).and(slope.lt(10)).multiply(0.8))
  .add(slope.gte(10).multiply(0.5))
  .toDouble()
  .rename('slope_factor');

// Combined recharge potential (infiltration x slope factor scaled to 0-1)
var rechargePotential = infiltrationFactor.multiply(slopeFactor).toDouble().rename('recharge_potential');

// Export DEM
Export.image.toDrive({
  image: elevation,
  description: 'TamilNadu_DEM_2023',
  scale: 100,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Export Slope
Export.image.toDrive({
  image: slope,
  description: 'TamilNadu_Slope_2023',
  scale: 100,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Export Soil Class
Export.image.toDrive({
  image: soilClass,
  description: 'TamilNadu_SoilClass_2023',
  scale: 500,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Export Infiltration Factor
Export.image.toDrive({
  image: infiltrationFactor,
  description: 'TamilNadu_InfiltrationFactor_2023',
  scale: 500,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Export Recharge Potential
Export.image.toDrive({
  image: rechargePotential,
  description: 'TamilNadu_RechargePotential_2023',
  scale: 100,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Visualization
Map.setCenter(78.5, 10.8, 8);
Map.addLayer(elevation, {min: 150, max: 500, palette: ['blue', 'green', 'yellow', 'red']}, 'Elevation');
Map.addLayer(slope, {min: 0, max: 20, palette: ['green', 'yellow', 'red']}, 'Slope (degrees)');
Map.addLayer(rechargePotential, {min: 0, max: 0.4, palette: ['red', 'yellow', 'green']}, 'Recharge Potential');

print('Recharge Potential Statistics:');
print(rechargePotential.reduceRegion({
  reducer: ee.Reducer.mean(),
  geometry: tamil_nadu,
  scale: 100,
  maxPixels: 1e13
}));
