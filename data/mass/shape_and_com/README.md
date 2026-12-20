# Floe shape and centre-of-mass position, F5–F7

One GeoJSON per satellite image (lon/lat, WGS84) with:
- the hand-corrected floe outline (Sentinel-1, 20 m pixels; property `kind` = "floe outline", with `area_km2`),
- the centre of mass for **uniform** thickness (area centroid of the outline),
- the centre of mass for a **linear thickness gradient** fitted to the GEM-2 surveys (plane h = a + bx + cy,
  stations weighted equally, clipped to the 5–95 % sample range),
- the buoys at the image time (`kind` = "buoy <name>").

`centre_of_mass.csv`: one row per image and method (uniform / gradient): lat, lon, x/y in metres east/north of the
10 km crop centre, the floe area, and for each buoy the offset east/north and the distance from that buoy (m).
Buoy positions are interpolated to the image time. Made by `mass/floe_mass.py`.
