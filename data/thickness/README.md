# GEM-2 / Magnaprobe surveys paired with rotation-buoy floes (Oden ArctSum-26)

Built by `../../build_thickness_set.py` (re-run after adding data). Figures: `../../figures/thickness/F*_thickness.png`.
Data processed on board by C. Andres (UVic); GEM thickness = channel f30030Hz_hcp_q.

| floe | station | done at buoy | notes |
|---|---|---|---|
| F5 | IS14a | 2026_09_ODN_ArctSum_01 | GEM + Magnaprobe (only station with snow data locally) |
| F5 | IS14b | OMB_808240 | only 22 m / 1 min of GEM |
| F5 | IS14c | OMB_294260 | |
| F6 | IS17a | SIMB3_841360 | |
| F6 | IS17b | 2026_09_ODN_ArctSum_02 | flat ~2.8 m section, possibly GEM saturation |
| F7 | IS18a | 2026_09_ODN_ArctSum_03 | |
| F7 | IS18b | OMB_298280 | |
| F7 | IS18c | OMB_469010 | buoy not in a floe pair (only 7 fixes, 16:32-19:30); orange star on map |

Magnaprobe files for 2026-09-05 and 2026-09-06 (IS17, IS18) failed to download from the shared drive
("TooManyRequests"); see `../Magnaprobe/Data/floe_stations/MISSING_files_failed_download.txt`.
Drop `Sep05_2026_snow_depth_QGIS.csv` / `Sep06_2026_snow_depth_QGIS.csv` anywhere under
`Thicknes_data/Magnaprobe/Data/` and re-run the script; they are matched automatically.

Files: `thickness_stations.csv` (one row per survey), `<floe>_<station>_gem_profile.csv` (1-s GEM profile,
floe-frame x/y, along-track distance), `<floe>_<station>_snow_ice.csv` (Magnaprobe points with time-matched GEM).

Buoys deployed within 5 km of a floe on its deployment day but not in a floe pair are drawn too (orange stars),
and floe buoys without a survey are labelled "(no GEM/Magnaprobe)".
