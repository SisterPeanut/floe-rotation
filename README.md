# Floe rotation sets

Website: https://sisterpeanut.github.io/floe-rotation/

Catalogue of sea-ice floes where 2–3 drifting buoys (OpenMetBuoy, SIMB3) stayed rigidly together,
so the turning of the buoy baseline gives the rotation of the floe. Each floe has its buoys, rigid period,
rotation and rigidity charts, caveats and downloadable CSV files (`data/`), plus a polar stereographic
(EPSG:3413) map of the floe tracks.

- `index.html` – the site (no build step; loads `data/site.json` and `data/land.json`)
- `data/F<n>_rotation.csv` – hourly rotation of every rigid segment of floe F<n>
- `data/F<n>_buoys.csv` – hourly buoy positions during the floe's rigid period
- `data/floes.csv`, `pair_segments.csv`, `triplet_segments.csv`, `all_floes_rotation.csv` – full catalogue
- `thickness.html` – GEM-2 ice thickness / Magnaprobe snow surveys on F5–F7, paired with the buoys
- `data/thickness/` – thickness figures, per-floe zips and `thickness_stations.csv` (written by `../build_thickness_set.py`)
- `satellite.html` – 10 km Sentinel-1 / MODIS crops around F5–F7 (first 10 days) with floe segmentation (image / outlines / floes)
- `data/satellite/` – crop PNGs, per-floe zips (GeoTIFF image + labels), `satellite_crops.csv` (written by `../satellite/seg/build_web_satellite.py`)
- `build_web_data.py` – regenerates `data/` from the analysis (`build_rotation_set.py`, run first)

Rotation is anticlockwise-positive, hourly, UTC, relative to each segment start. The floe centre is the
buoy midpoint/centroid for now; a better centre-of-mass estimate will follow.
