// ============================================
// Evapotranspiration (Water Demand)
// MODIS ET Data
// ============================================

// Define study area (Entire Tamil Nadu, India)
var tamil_nadu = ee.Geometry.Rectangle([75.5, 7.9, 80.6, 13.6]);

// Date range
var startDate = '2023-01-01';
var endDate = '2023-12-31';

// Load MODIS ET (MOD16A2 - 8-day product)
var modisET = ee.ImageCollection('MODIS/006/MOD16A2')
  .filterBounds(tamil_nadu)
  .filterDate(startDate, endDate)
  .select('ET'); // ET in kg/m^2/8days

// Convert to annual ET (mm/year)
// 1 kg/m^2 = 1 mm of water
// MOD16A2 gives 8-day values, so multiply by 46 (365/8)
var annualET = modisET.sum().multiply(46).toDouble().rename('ET_annual');

// Export annual ET
Export.image.toDrive({
  image: annualET,
  description: 'TamilNadu_ET_Annual_2023',
  scale: 1000,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Visualization
Map.setCenter(78.5, 10.8, 8);
Map.addLayer(annualET, {min: 0, max: 2000, palette: ['blue', 'cyan', 'yellow', 'red']}, 'Annual ET (mm)');

print('Annual ET Statistics:');
print(annualET.reduceRegion({
  reducer: ee.Reducer.mean(),
  geometry: tamil_nadu,
  scale: 1000,
  maxPixels: 1e13
}));
