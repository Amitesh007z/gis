// ============================================
// NDVI & Crop Intensity Detection
// Study Area: Entire Tamil Nadu, India
// ============================================

// Define study area (Entire Tamil Nadu, India)
var tamil_nadu = ee.Geometry.Rectangle([75.5, 7.9, 80.6, 13.6]);

// Date range (1 year: Jan-Dec)
var startDate = '2023-01-01';
var endDate = '2023-12-31';

// Load Sentinel-2 data
var s2 = ee.ImageCollection('COPERNICUS/S2_SR')
  .filterBounds(tamil_nadu)
  .filterDate(startDate, endDate)
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 30))
  .map(function(img) {
    var ndvi = img.normalizedDifference(['B8', 'B4']).rename('NDVI');
    return img.addBands(ndvi);
  });

// Compute monthly NDVI
var months = ee.List.sequence(1, 12);
var monthlyNDVI = months.map(function(m) {
  m = ee.Number(m);  // ensure ee.Number

  var start = ee.Date.fromYMD(2023, m, 1);  // ✅ FIX
  var end = start.advance(1, 'month');

  var monthly = s2
    .filterDate(start, end)
    .select('NDVI')
    .median();

  return monthly.set('system:time_start', start.millis());
});

// Convert to ImageCollection
var ndviTimeSeries = ee.ImageCollection.fromImages(monthlyNDVI);

// Detect crop intensity (number of peaks/cycles)
var ndviMean = ndviTimeSeries.mean();
var ndviStd = ndviTimeSeries.reduce(ee.Reducer.stdDev());

// Classification: High NDVI = high crop intensity
var cropIntensity = ndviMean.gt(0.5).toDouble().rename('crop_intensity');

// Export NDVI map
Export.image.toDrive({
  image: ndviMean,
  description: 'TamilNadu_NDVI_2023',
  scale: 100,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Export Crop Intensity map
Export.image.toDrive({
  image: cropIntensity,
  description: 'TamilNadu_CropIntensity_2023',
  scale: 100,
  region: tamil_nadu,
  fileFormat: 'GeoTIFF',
  maxPixels: 1e13
});

// Visualization
Map.setCenter(78.5, 10.8, 8);
Map.addLayer(ndviMean, {min: -1, max: 1, palette: ['red', 'yellow', 'green']}, 'NDVI');
Map.addLayer(cropIntensity, {min: 0, max: 1, palette: ['lightgray', 'green']}, 'Crop Intensity');
