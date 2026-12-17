"""Build the data files for the floe-rotation website (web/index.html).

Run after build_rotation_set.py (OMB env):  python web/build_web_data.py
Writes web/data/: site.json (everything the page shows), land.json (EPSG:3413 land outline + graticule),
F<n>_rotation.csv / F<n>_buoys.csv per floe, and copies of the catalogue CSVs.
"""
import json, os, shutil, sys
import numpy as np, pandas as pd, xarray as xr
from pyproj import Transformer
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROT = os.path.dirname(HERE)
sys.path.insert(0, ROT)
import build_rotation_set as B  # noqa: E402

DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SIC = "/nobackup/proj/disk/snic2021-23-400/personal/moa/Moa_Inertial/Data/raw/sic/n6250/2018/asi-AMSR2-n6250-20180918-v5.4.nc"
MASK = "/nobackup/proj/disk/snic2021-23-400/personal/moa/Moa_Inertial/Data/interim/sic_landmask.npy"
to3413 = Transformer.from_crs("EPSG:4326", "EPSG:3413", always_xy=True)

# hand-written context per floe (what the catalogue numbers cannot say)
ODN_NOTE = ("Oden ArctSum-26 expedition floe: ice thickness and GoPro imagery exist for this floe "
            "and will be linked here.")
ASK_NOTE = ("No thickness or imagery in hand yet: we will reach out to the deploying group for ice "
            "thickness, floe size and photos.")
INFO = {
    "F1": dict(region="Fram Strait / East Greenland", group="CIRFA (UiT)", quality="high",
               story="Three buoys deployed within hours on 26 Apr 2022, a 2.2 / 2.3 / 4.5 km triangle that "
                     "stayed rigid for 15 days.",
               caveats=["After 11 May, 206759 and 206810 stay together for 2 more days and turn 34° while 206770 "
                        "no longer matches: probably a piece that broke off and rotated by itself. Treat that "
                        "tail as uncertain."],
               extra=ASK_NOTE, odn=False),
    "F2": dict(region="Fram Strait / East Greenland", group="CIRFA (UiT)", quality="high",
               story="Deployed 2 May 2022, locked together from 9–10 May. All three were rigid until 15 May; "
                     "206761 and 206812 stayed 6.26 km apart for 22 days. A very large floe with small rotation.",
               caveats=["The first week after deployment is not rigid (the buoys were still settling)."],
               extra=ASK_NOTE, odn=False),
    "F3": dict(region="North of Svalbard", group="Chalmers", quality="high",
               story="806 m apart, steady to ±2 m for 11 days, while the floe turned from −40° to +145°.",
               caveats=[], extra=ASK_NOTE, odn=False),
    "F4": dict(region="North of Svalbard (MIZ)", group="SvalMIZ-24", quality="medium",
               story="Only 58 m apart. Rotation is clear but GPS noise gives about ±3.5° angle noise: smooth it "
                     "before use.",
               caveats=["Separation drops from 55 to 45 m on 23–24 Apr: probably a crack, so the segment ends there."],
               extra=ASK_NOTE, odn=False),
    "F5": dict(region="Arctic Ocean north of Svalbard (83°N)", group="SvalMIZ-26", quality="doubtful",
               story="13.2 km apart, steady for 5 days. Probably consolidated pack moving as one sheet rather "
                     "than a single floe.",
               caveats=["Baseline > 10 km: kept for completeness, not a confirmed single floe."],
               extra=ASK_NOTE, odn=False),
    "F6": dict(region="Central Arctic (Oden ArctSum-26)", group="Oden ArctSum-26", quality="high",
               story="Two web-fleet OMBs (294260, 808240) plus ODN_ArctSum_01: a 2.7 / 3.1 / 3.3 km triangle, "
                     "rigid for 37 days (fit error about 2 m), turning −174° to +35°.",
               caveats=["294260 stops on 7 Oct; 808240 and ODN_01 stay together until 29 Oct."],
               extra=ODN_NOTE, odn=True),
    "F7": dict(region="Central Arctic (Oden ArctSum-26)", group="Oden ArctSum-26", quality="high",
               story="SIMB3 841360 and ODN_ArctSum_02, 526 m apart (±3–4 m) from 5 Sep to 12 Oct 2026.",
               caveats=["The SIMB3 reports every 4 h, so its rotation has one point every 4 h.",
                        "Short noisy break on 25–27 Sep: separation is the same before and after (525.7 / 525.9 m), "
                        "but rotation restarts from 0 in the second segment."],
               extra=ODN_NOTE, odn=True),
    "F8": dict(region="Central Arctic (Oden ArctSum-26)", group="Oden ArctSum-26", quality="medium",
               story="OMB 298280 and ODN_ArctSum_03, 1873 m apart (±2 m) for 5 days.",
               caveats=["OMB 469010 kept a constant distance to both for its only 3 hours of data: possibly a "
                        "third buoy on this floe, too short to include."],
               extra=ODN_NOTE, odn=True),
}


def r(v, n=2):
    return None if v is None or (isinstance(v, float) and not np.isfinite(v)) else round(float(v), n)


def land_and_grid():
    with xr.open_dataset(SIC) as ds:
        x, y = ds.x.values / 1e3, ds.y.values / 1e3
    m = np.load(MASK).astype(float)
    if m.shape != (len(y), len(x)):
        m = m.T
    s = 2
    fig = plt.figure()
    cs = plt.contour(x[::s], y[::s], m[::s, ::s], levels=[0.5])
    paths = []
    for p in cs.get_paths():
        for poly in p.to_polygons():
            if len(poly) < 12:
                continue
            poly = np.round(poly).astype(int)
            keep = [0] + [i for i in range(1, len(poly)) if (poly[i] != poly[i - 1]).any()]
            poly = poly[keep]
            if np.abs(poly).max() > 4500:
                poly = np.clip(poly, -4500, 4500)
            paths.append(poly.tolist())
    plt.close(fig)
    grid = []
    for lat in (60, 70, 80):
        lo = np.arange(-180, 181, 3)
        gx, gy = to3413.transform(lo, np.full(lo.shape, lat))
        grid.append(dict(label=f"{lat}°N", pts=np.round(np.c_[gx, gy] / 1e3).astype(int).tolist()))
    for lon in range(-180, 180, 30):
        la = np.arange(55, 90.1, 1)
        gx, gy = to3413.transform(np.full(la.shape, lon), la)
        grid.append(dict(label=f"{abs(lon)}°{'E' if lon > 0 else ('W' if lon < 0 else '')}",
                         pts=np.round(np.c_[gx, gy] / 1e3).astype(int).tolist()))
    return dict(land=paths, grid=grid, mask_mask_note="AMSR2 6.25 km land mask (EPSG:3411 grid, drawn in EPSG:3413)")


def main():
    floes = pd.read_csv(f"{ROT}/floes.csv", parse_dates=["start", "end"])
    rot = pd.read_parquet(f"{ROT}/rotation_set.parquet")
    pairs = pd.read_csv(f"{ROT}/pair_segments.csv", parse_dates=["start", "end"])
    trips = pd.read_csv(f"{ROT}/triplet_segments.csv", parse_dates=["start", "end"])
    tracks = B.load_tracks()

    out = []
    for f in floes.itertuples():
        fl = f.floe
        rf = rot[rot.floe == fl].copy()
        buoys = f.buoys.split("|")
        segs = []
        for sid, g in rf.groupby("segment_id", sort=False):
            g = g.sort_values("time")
            if sid.startswith("T_"):
                row = trips[trips.floe_id == sid].iloc[0]
                stats = dict(sep_or_sides=f"{row.side_ab_m:.0f} / {row.side_ac_m:.0f} / {row.side_bc_m:.0f} m",
                             spread=f"fit rms {row.fit_rms_median_m:.1f} m", hours=row.hours,
                             net=row.net_rotation_deg, maxabs=row.max_abs_rotation_deg)
            else:
                row = pairs[pairs.floe_id == sid].iloc[0]
                stats = dict(sep_or_sides=f"{row.sep_median_m:.0f} m", spread=f"± {row.sep_std_m:.1f} m",
                             hours=row.hours, net=row.net_rotation_deg, maxabs=row.max_abs_rotation_deg)
            ok = g.theta_deg.notna()
            segs.append(dict(id=sid, kind=g.kind.iloc[0], buoys=g.buoys.iloc[0].split("|"),
                             start=str(g.time.iloc[0])[:16], end=str(g.time.iloc[-1])[:16],
                             hours=r(stats["hours"], 0), size=stats["sep_or_sides"], spread=stats["spread"],
                             net=r(stats["net"], 1), maxabs=r(stats["maxabs"], 1),
                             t=[int(t.timestamp()) for t in g.time[ok]],
                             th=[r(v, 2) for v in g.theta_deg[ok]],
                             q=[r(v, 1) for v in (g.fit_rms_m if g.kind.iloc[0] == "triplet" else g.sep_m)[ok]]))
        # charted series: triplets if any, else all pair segments
        main_kind = "triplet" if any(s["kind"] == "triplet" for s in segs) else "pair"
        for s in segs:
            s["main"] = s["kind"] == main_kind
        # floe centre track (km, EPSG:3413) from the charted segments
        cen = rf[rf.segment_id.isin([s["id"] for s in segs if s["main"]])].sort_values("time")
        cen = cen.dropna(subset=["x_c"]).iloc[::3]
        track = np.round(np.c_[cen.x_c, cen.y_c] / 1e3, 1).tolist()
        # buoy positions during the floe period (download)
        rows = []
        for b in buoys:
            h = tracks[b]["h"].loc[f.start:f.end].dropna()
            rows.append(pd.DataFrame({"buoy": b, "time": h.index, "lat": h.lat.round(6),
                                      "lon": ((h.lon + 180) % 360 - 180).round(6),
                                      "x_3413_m": h.x.round(1), "y_3413_m": h.y.round(1)}))
        bdf = pd.concat(rows).sort_values(["buoy", "time"])
        bdf.to_csv(f"{DATA}/{fl}_buoys.csv", index=False)
        rcsv = rf.rename(columns={"theta_deg": "rotation_deg_ccw", "rot_rate_deg_h": "rotation_rate_deg_h",
                                  "x_c": "x_centre_3413_m", "y_c": "y_centre_3413_m",
                                  "lat_c": "lat_centre", "lon_c": "lon_centre",
                                  "theta_true_az_deg": "baseline_azimuth_true_deg"})
        rcsv["lon_centre"] = (rcsv.lon_centre + 180) % 360 - 180
        rcsv.round(4).to_csv(f"{DATA}/{fl}_rotation.csv", index=False)
        info = INFO[fl]
        out.append(dict(id=fl, campaign=f.campaign, buoys=buoys, n=int(f.n_buoys),
                        start=str(f.start)[:16], end=str(f.end)[:16],
                        days=r((f.end - f.start) / pd.Timedelta("1D"), 1),
                        base_min=r(f.baseline_min_m, 0), base_max=r(f.baseline_max_m, 0),
                        maxabs=r(f.max_abs_rotation_deg, 1), noise=r(f.angle_noise_deg, 2),
                        lat=r(cen.lat_c.median(), 2), lon=r(((cen.lon_c + 180) % 360 - 180).median(), 1),
                        track=track, segs=segs,
                        files=[dict(name=f"{fl}_rotation.csv", rows=len(rcsv),
                                    what="hourly rotation of every segment"),
                               dict(name=f"{fl}_buoys.csv", rows=len(bdf),
                                    what="hourly buoy positions (lat/lon + EPSG:3413)")],
                        **info))
    for fn in ("floes.csv", "pair_segments.csv", "triplet_segments.csv"):
        shutil.copy(f"{ROT}/{fn}", f"{DATA}/{fn}")
    rot.rename(columns={"segment_id": "segment_id"}).round(4).to_csv(f"{DATA}/all_floes_rotation.csv", index=False)
    site = dict(generated=pd.Timestamp.now().strftime("%Y-%m-%d"), floes=out,
                params=dict(tol=B.TOL_ABS_M, std=B.MAX_SEP_STD_M, minseg=B.MIN_SEG_H, steady=B.STEADY_RANGE_M,
                            merge=B.MERGE_GAP_H, minfloe=B.MIN_FLOE_H, minsep=B.MIN_SEP_M, path=B.MIN_PATH_KM,
                            speed=B.MAX_MED_SPEED, maxsep=B.MAX_SEP_M),
                counts=dict(pairs=len(pairs), triplets=len(trips), buoys=len(tracks)))
    json.dump(site, open(f"{DATA}/site.json", "w"), separators=(",", ":"))
    json.dump(land_and_grid(), open(f"{DATA}/land.json", "w"), separators=(",", ":"))
    for fn in sorted(os.listdir(DATA)):
        print(f"{fn:28s} {os.path.getsize(f'{DATA}/{fn}') / 1e3:8.1f} kB")


if __name__ == "__main__":
    main()
