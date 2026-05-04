// ============================================
// Rainfall Extraction
// CHIRPS Daily Data
// ============================================

// Define study area (Entire Tamil Nadu, India)
var tamil_nadu = ee.Geometry.Rectangle([75.5, 7.9, 80.6, 13.6]);

// Date range
var startDate = '2023-01-01';
var endDate = '2023-12-31';

// Load CHIRPS daily rainfall
var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY')
  .filterBounds(tamil_nadu)
  .filterDate(startDate, endDate)
  .select('precipitation');

// Compute annual rainfall (sum of daily)
var annualRainfall = chirps.sum().toDouble().rename('rainfall_annual');

// Export annual rainfall
Export.image.toDrive({
  image: annualRainfall,
  description: 'TamilNadu_Rainfall_Annual_2023',
  scale: 5000,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Monthly rainfall for analysis
var months = ee.List.sequence(1, 12);
var monthlyRainfall = months.map(function(m) {
  var mStr = m < 10 ? '0' + m : '' + m;
  var start = ee.Date.parse('YYYY-MM-dd', '2023-' + mStr + '-01');
  var end = start.advance(1, 'month');
  var monthly = chirps.filterDate(start, end).sum();
  return monthly.set('month', m);
});

// Visualization
Map.setCenter(78.5, 10.8, 8);
Map.addLayer(annualRainfall, {min: 200, max: 1500, palette: ['orange', 'yellow', 'lightblue', 'blue']}, 'Annual Rainfall (mm)');

print('Annual Rainfall Statistics:');
print(annualRainfall.reduceRegion({
  reducer: ee.Reducer.mean(),
  geometry: tamil_nadu,
  scale: 5000,
  maxPixels: 1e13
}));

print('Rainfall Range:');
print(annualRainfall.reduceRegion({
  reducer: ee.Reducer.minMax(),
  geometry: tamil_nadu,
  scale: 5000,
  maxPixels: 1e13
}));
