# GEM-2 / Magnaprobe surveys paired with rotation-buoy floes (Oden ArctSum-26)

Built by `../../build_thickness_set.py` (re-run after adding data). Figures: `../../figures/thickness/F*_thickness.png`.
Data processed on board by C. Andres (UVic); GEM thickness = channel f30030Hz_hcp_q.

| floe | station | done at buoy | notes |
|---|---|---|---|
| F5 | IS14a | 2026_09_ODN_ArctSum_01 | GEM + Magnaprobe |
| F5 | IS14b | OMB_808240 | only 22 m / 1 min of GEM; no Magnaprobe survey |
| F5 | IS14c | OMB_294260 | no Magnaprobe survey |
| F6 | IS17a | SIMB3_841360 | GEM + Magnaprobe + snow pit + ice core (see below) |
| F6 | IS17b | 2026_09_ODN_ArctSum_02 | flat ~2.8 m section, possibly GEM saturation |
| F7 | IS18a | 2026_09_ODN_ArctSum_03 | |
| F7 | IS18b | OMB_298280 | |
| F7 | IS18c | OMB_469010 | buoy not in a floe pair (only 7 fixes, 16:32-19:30); orange star on map |

Magnaprobe: per-station extracts from C. Andres (`../Magnaprobe/Data/floe_stations/IS*_magnaprobe.csv`,
received 2026-12-19), matched to the GEM in time (+-2 s). IS14b and IS14c had no Magnaprobe survey.

IS17a snow pit and ice core: `IS17a_snow_pit_density.csv` (five 3-cm layers, bulk 268 kg/m3) and
`IS17a_ice_core.csv` (salinity, conductivity to 110 cm), DIGITISED from the cruise-report figure
(`../ice_core_snow_pit/`), figure `F6_IS17a_core_snowpit.png`. In the F6 and all-floes zips.

Files: `thickness_stations.csv` (one row per survey), `<floe>_<station>_gem_profile.csv` (1-s GEM profile,
floe-frame x/y, along-track distance), `<floe>_<station>_snow_ice.csv` (Magnaprobe points with time-matched GEM).

Buoys deployed within 5 km of a floe on its deployment day but not in a floe pair are drawn too (orange stars),
and floe buoys without a survey are labelled "(no GEM/Magnaprobe)".
