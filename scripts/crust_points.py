"""Equal-area sample points on today's continental and transitional crust, shared by the DTAT scripts.

Heights: ETOPO 2022 bedrock. Provinces: Hasterok et al. (2022). Both are read by path from Noah's Pangea v2.
Thickness: CRUST1.0 (read by path from Noah's Pangea v1) and Afonso et al. (2019) (data/afonso_2019, needs h5py;
set DTAT_PYLIB to a folder that holds it if it is not installed).
"""
import os
import sys

import numpy as np
import shapefile
from shapely import contains_xy
from shapely.geometry import shape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = os.path.dirname(ROOT)
V2 = os.path.join(UP, "Noah's Pangea v2", "data")
CRUST1 = os.path.join(UP, "Noah's Pangea v1", "data", "reference", "crust1", "crust1.bnds")
N = 400_000
KM2 = 5.101e8 / N           # area of one point, km2
G, RHO, RHO_M, RHO_W = 9.81, 2800.0, 3300.0, 1030.0     # m/s2; crust, mantle, seawater in kg/m3
WET = (RHO_M - RHO_W) / RHO_M   # floating crust under water: height without its water = height x WET


def points():
    """dict of arrays: lat, lon, h (m), type, crust, continent; one entry per point on the crust."""
    txt = open(os.path.join(V2, "etopo2022", "etopo2022_bed_stride15.ascii"), encoding="utf-8").read()
    z, rest = txt.split("z.z[720][1440]")[1].split("z.lat[720]")
    lat, lon = (np.array([float(v) for v in s.replace("\n", " ").split(",") if v.strip()]) for s in rest.split("z.lon[1440]"))
    z = np.array([[float(v) for v in r.split(",")[1:]] for r in z.strip().splitlines() if r.startswith("[")])
    k = np.arange(N) + 0.5
    la = np.degrees(np.arcsin(1 - 2 * k / N))
    lo = (np.degrees(np.pi * (1 + 5 ** 0.5) * k) + 180) % 360 - 180
    i = np.clip(np.round((la - lat[0]) / (lat[1] - lat[0])).astype(int), 0, 719)
    j = np.clip(np.round((lo - lon[0]) / (lon[1] - lon[0])).astype(int), 0, 1439)
    typ, crust, cont = (np.full(N, "", dtype="<U24") for _ in range(3))
    src = shapefile.Reader(os.path.join(V2, "hasterok_2022", "global_gprv"), encoding="utf-8", encodingErrors="replace")
    for rec, s in zip(src.records(), src.shapes()):
        r = rec.as_dict()
        if r["crust_type"] not in ("continental", "transitional"):
            continue
        g = shape(s.__geo_interface__)
        x0, y0, x1, y1 = g.bounds
        c = np.where((lo >= x0) & (lo <= x1) & (la >= y0) & (la <= y1))[0]
        c = c[contains_xy(g, lo[c], la[c])]
        crust[c], cont[c] = r["crust_type"], r["continent"] or "none given"
        typ[c] = np.where(np.isin(typ[c], ["craton", "shield"]), typ[c], r["prov_type"])
    m = crust != ""
    return dict(lat=la[m], lon=lo[m], h=z[i, j][m], type=typ[m], crust=crust[m], continent=cont[m])


def thickness(lat, lon):
    """Crust thickness (km, without water and ice) at the points, from two models."""
    b = np.loadtxt(CRUST1)
    i = np.clip(np.floor(90 - lat).astype(int), 0, 179)
    j = np.clip(np.floor(lon + 180).astype(int), 0, 359)
    q = b[i * 360 + j]
    if os.environ.get("DTAT_PYLIB"):
        sys.path.insert(0, os.environ["DTAT_PYLIB"])
    import h5py
    with h5py.File(os.path.join(ROOT, "data", "afonso_2019", "crustal-thickness-griddata.nc"), "r") as f:
        z, al, ao = (np.array(f[k], dtype=float) for k in ("z", "lat", "lon"))
    i = np.clip(np.round((lat - al[0]) / (al[1] - al[0])).astype(int), 0, len(al) - 1)
    j = np.round((lon - ao[0]) / (ao[1] - ao[0])).astype(int) % len(ao)
    return {"CRUST1.0": q[:, 2] - q[:, 8], "Afonso 2019": z[i, j] / 1e3}


def relief_cost(z):
    """J/m2 for each column to go from one even floating layer to today's height z (m), sea at today's level.
    Crust is moved, not made: what a thin column loses is valued at the average level, where a thick one gains it."""
    a = np.where(z < 0, z * WET, z).mean()
    kd = RHO * G * RHO_M / (RHO_M - RHO)
    kw = (RHO - RHO_W) * G * (RHO_M - RHO_W) / (RHO_M - RHO)
    return np.where(z >= 0, kd * (z - a) ** 2 / 2, kd * a * a / 2 - kd * a * z * WET + kw * z * z / 2)
