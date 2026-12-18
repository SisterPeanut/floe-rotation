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
EXP = "Canada–Sweden Arctic Ocean 2026 expedition (icebreaker Oden)"
EXP_NOTE = ("Deployed during the Canada–Sweden Arctic Ocean 2026 expedition. Ice thickness (GEM-2) and snow depth "
            "(Magnaprobe) were measured around the buoys; GoPro footage links will be added here.")
ASK_NOTE = "No thickness or photos yet. We will ask the deploying group for ice thickness, floe size and photos."
INFO = {
    "F1": dict(region="Fram Strait", group="CIRFA (UiT)", quality="high",
               story="Three buoys deployed on 26 Apr 2022, 2.3–4.5 km apart. Rigid for 15 days.",
               caveats=["After 11 May, 206759 and 206810 stay together for two more days and turn 34° while 206770 "
                        "no longer follows them. Possibly a piece that broke off; treat that tail as uncertain."],
               extra=ASK_NOTE, exp=False),
    "F2": dict(region="Fram Strait", group="CIRFA (UiT)", quality="high",
               story="Deployed 2 May 2022 and rigid from 9–10 May. All three buoys rigid until 15 May; 206761 and "
                     "206812 stayed 6.26 km apart for 22 days. Large floe, small rotation.",
               caveats=["The first week after deployment is not rigid."],
               extra=ASK_NOTE, exp=False),
    "F3": dict(region="North of Svalbard", group="Chalmers", quality="high",
               story="806 m apart, steady to ±2 m for 11 days, while the floe turned between −40° and +145°.",
               caveats=[],
               extra="No thickness or photos yet. We will ask Leif at Chalmers for data on this floe.", exp=False),
    "F4": dict(region="North of Svalbard", group="SvalMIZ-24", quality="medium",
               story="Only 58 m apart, so GPS noise gives about ±3.5° angle noise. Smooth before use.",
               caveats=["Separation drops from 55 to 45 m on 23–24 Apr, probably a crack; the segment ends there."],
               extra=ASK_NOTE, exp=False),
    "F5": dict(region="Central Arctic", group=EXP, quality="high",
               station="IS14 (31 Aug 2026): ODN_ArctSum_01 = IS14a (thermistor buoy), OMB 808240 = IS14b, "
                       "OMB 294260 = IS14c",
               story="OMB 294260, OMB 808240 and ODN_ArctSum_01, 2.7–3.3 km apart. Rigid for 37 days (fit error "
                     "about 2 m); rotation between −174° and +35°.",
               caveats=["294260 stops on 7 Oct; 808240 and ODN_01 stay together until 29 Oct."],
               extra=EXP_NOTE, exp=True),
    "F6": dict(region="Central Arctic", group=EXP, quality="high",
               station="IS17 (5 Sep 2026): SIMB3 841360 = IS17a, ODN_ArctSum_02 = IS17b (thermistor buoy)",
               story="SIMB3 841360 and ODN_ArctSum_02, 526 m apart (±3–4 m) from 5 Sep to 12 Oct 2026.",
               caveats=["The SIMB3 reports every 4 h, so rotation has one point every 4 h.",
                        "Short break on 25–27 Sep. Separation is the same before and after (525.7 / 525.9 m), "
                        "but rotation restarts from 0 in the second segment."],
               extra=EXP_NOTE, exp=True),
    "F7": dict(region="Central Arctic", group=EXP, quality="medium",
               station="IS18 (6 Sep 2026): ODN_ArctSum_03 = IS18a (thermistor buoy), OMB 298280 = IS18b; "
                       "OMB 469010 = IS18c",
               story="OMB 298280 and ODN_ArctSum_03, 1873 m apart (±2 m) for 5 days.",
               caveats=["OMB 469010 (IS18c, same ice station) kept a constant distance to both during its only "
                        "3 hours of data, so it was probably on this floe too."],
               extra=EXP_NOTE, exp=True),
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


SENS = {"s1_ew": "Sentinel-1 radar (EW)", "s1_iw": "Sentinel-1 radar (IW)", "s2": "Sentinel-2 optical",
        "modis": "MODIS optical 250 m"}
CLEAR = 30  # % cloud cover counted as clear


def satellite(fl):
    """Per-floe satellite summary + downloadable image list (from satellite/floe_sat_inventory.py)."""
    s = pd.read_csv(f"{ROT}/satellite/floe_sat_images.csv", parse_dates=["time"])
    s = s[s.floe == fl].sort_values("time")
    rows = s.assign(window="rigid period")
    o = f"{ROT}/satellite/oden_first10days_images.csv"
    first = None
    if os.path.exists(o):
        d = pd.read_csv(o, parse_dates=["image_time_start", "deployed"])
        d = d[d.floe == fl]
        if len(d):
            dep = d.deployed.iloc[0]
            first = dict(deployed=str(dep)[:16], buoy=d.buoy.iloc[0], station=d.station.iloc[0], windows=[])
            for w in (5, 10):
                x = d[d.days_after_deploy <= w]
                first["windows"].append(dict(days=w, radar=int(x.image_sensor.str.startswith("s1").sum()),
                                             s2=int((x.image_sensor == "s2").sum()),
                                             modis=int((x.image_sensor == "modis").sum()),
                                             clear=int(((x.image_sensor != "s1_ew") & (x.image_sensor != "s1_iw")
                                                        & (x.image_cloud_cover < CLEAR)).sum())))
            first["radar_days"] = [round(v, 1) for v in d[d.image_sensor.str.startswith("s1")].days_after_deploy]
            extra = d[~d.image_id.isin(s.image_id)].rename(columns={
                "image_id": "image_id", "image_sensor": "sensor", "image_platform": "platform",
                "image_time_start": "time", "image_cloud_cover": "cloud_cover", "image_download_url": "download_url"})
            extra["size_mb"] = (extra.image_size_bytes / 1e6).round(1)
            extra["buoys"] = extra.buoy
            rows = pd.concat([rows, extra.assign(window="first 10 days after deployment")])
    rows = rows.sort_values("time")
    rows["sensor_name"] = rows.sensor.map(SENS)
    rows["cloud_cover"] = rows.cloud_cover.where(~rows.sensor.str.startswith("s1")).round(1)
    out = rows[["image_id", "sensor_name", "platform", "time", "cloud_cover", "size_mb", "buoys", "window",
                "download_url"]].rename(columns={"sensor_name": "sensor", "cloud_cover": "cloud_cover_pct",
                                                 "buoys": "buoys_in_image"})
    fn = f"{fl}_satellite_images.csv"
    out.to_csv(f"{DATA}/{fn}", index=False)
    by = []
    for k, name in SENS.items():
        x = s[s.sensor == k]
        if not len(x):
            continue
        opt = not k.startswith("s1")
        clear = x[x.cloud_cover < CLEAR] if opt else x
        by.append(dict(name=name, n=len(x), clear=len(clear) if opt else None,
                       days=sorted({t.strftime("%d %b") for t in clear.time},
                                   key=lambda v: pd.Timestamp(v + " 2000")) if k != "modis" else None))
    return dict(by=by, first=first, file=dict(name=fn, rows=len(out),
                                               what="satellite images over the floe, with download links"))


PROC = "/nobackup/proj/disk/snic2021-23-400/personal/moa/Moa_Inertial/processed_OMB"


def waves(fl, campaign, buoys, t0, t1):
    """Cut each buoy's <buoy>_waves.nc to the floe's rigid period and zip them (F<n>_waves.zip)."""
    import tempfile, zipfile
    fn = f"{fl}_waves.zip"
    have, n = [], 0
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(f"{DATA}/{fn}", "w", zipfile.ZIP_DEFLATED) as z:
        for b in buoys:
            src = f"{PROC}/{campaign}/{b}/{b}_waves.nc"
            if not os.path.exists(src):
                continue
            with xr.open_dataset(src) as d:
                c = d.sel(time=slice(t0, t1)).load()
            if not c.sizes["time"]:
                continue
            c.attrs.update(
                title=c.attrs.get("title", b) + f", cut to floe {fl} rigid period",
                floe=fl, floe_rigid_period=f"{t0:%Y-%m-%d %H:%M} to {t1:%Y-%m-%d %H:%M} UTC",
                time_coverage_start=str(c.time.values[0])[:19] + "Z",
                time_coverage_end=str(c.time.values[-1])[:19] + "Z",
                history=c.attrs.get("history", "") + f"; {pd.Timestamp.now():%Y-%m-%d} cut to floe {fl} "
                        "rigid period for the floe-rotation website",
                source_file=f"processed_OMB/{campaign}/{b}/{b}_waves.nc")
            out = f"{tmp}/{fl}_{b}_waves.nc"
            enc = {v: {"zlib": True, "complevel": 4} for v in c.data_vars if c[v].dtype.kind == "f"}
            c.to_netcdf(out, encoding=enc)
            z.write(out, os.path.basename(out))
            have.append(b)
            n += c.sizes["time"]
    if not have:
        os.remove(f"{DATA}/{fn}")
        return None, []
    return dict(name=fn, rows=n, what=f"wave spectra, Hs, Tm01, T02 (NetCDF, rigid period): "
                                      f"{', '.join(have)}"), have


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
        sat = satellite(fl)
        wfile, wbuoys = waves(fl, f.campaign, buoys, f.start, f.end)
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
                                    what="hourly buoy positions (lat/lon + EPSG:3413)"),
                               sat["file"]] + ([wfile] if wfile else []),
                        waves=dict(buoys=wbuoys, missing=[b for b in buoys if b not in wbuoys]),
                        sat=dict(by=sat["by"], first=sat["first"]),
                        **info))
    for fn in ("floes.csv", "pair_segments.csv", "triplet_segments.csv"):
        shutil.copy(f"{ROT}/{fn}", f"{DATA}/{fn}")
    rot.rename(columns={"segment_id": "segment_id"}).round(4).to_csv(f"{DATA}/all_floes_rotation.csv", index=False)
    site = dict(generated=pd.Timestamp.now().strftime("%Y-%m-%d"), floes=out,
                params=dict(tol=B.TOL_ABS_M, std=B.MAX_SEP_STD_M, minseg=B.MIN_SEG_H, steady=B.STEADY_RANGE_M,
                            merge=B.MERGE_GAP_H, minfloe=B.MIN_FLOE_H, minsep=B.MIN_SEP_M, path=B.MIN_PATH_KM,
                            speed=B.MAX_MED_SPEED, maxsep=B.MAX_SEP_M, maxfloe=B.MAX_FLOE_SEP_M),
                counts=dict(pairs=len(pairs), triplets=len(trips), buoys=len(tracks)))
    json.dump(site, open(f"{DATA}/site.json", "w"), separators=(",", ":"))
    json.dump(land_and_grid(), open(f"{DATA}/land.json", "w"), separators=(",", ":"))
    for fn in sorted(os.listdir(DATA)):
        print(f"{fn:28s} {os.path.getsize(f'{DATA}/{fn}') / 1e3:8.1f} kB")


if __name__ == "__main__":
    main()
