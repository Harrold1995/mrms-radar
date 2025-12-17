import gzip
import io
import time
from dataclasses import dataclass

import httpx
import numpy as np
import xarray as xr
from PIL import Image

from palette import to_rgba

# MRMS RALA "latest" file (refresh later -> new data)
MRMS_LATEST_URL = "https://mrms.ncep.noaa.gov/2D/ReflectivityAtLowestAltitude/MRMS_ReflectivityAtLowestAltitude.latest.grib2.gz"

# Simple CONUS bounds so overlay lines up well visually
CONUS_BOUNDS = {"south": 20.0, "west": -130.0, "north": 55.0, "east": -60.0}

@dataclass
class RadarProduct:
    png_bytes: bytes
    fetched_at_unix: int
    bounds: dict
    valid_time: str

_cache: RadarProduct | None = None
_cache_ts: float = 0.0
CACHE_SECONDS = 120  # cache 2 minutes to reduce heavy GRIB decode

async def fetch_latest_grib2_gz() -> bytes:
    async with httpx.AsyncClient(timeout=45) as client:
        r = await client.get(MRMS_LATEST_URL)
        r.raise_for_status()
        return r.content

def decode_grib2_to_dbz(grib2_bytes: bytes) -> tuple[np.ndarray, str]:
    import os
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".grib2", delete=False) as tmp:
        tmp.write(grib2_bytes)
        tmp_path = tmp.name

    try:
        ds = xr.open_dataset(tmp_path, engine="cfgrib")
        var_name = list(ds.data_vars.keys())[0]
        da = ds[var_name]
        arr = da.values.astype(np.float32)
        arr = np.where(np.isfinite(arr), arr, np.nan)

        valid_time = ""
        if "time" in ds.coords:
            try:
                valid_time = str(ds["time"].values)
            except Exception:
                valid_time = ""
        return arr, (valid_time or "")
    finally:
        try:
            os.remove(tmp_path)
        except Exception:
            pass

def dbz_to_png(dbz: np.ndarray) -> bytes:
    rgba = to_rgba(dbz)
    img = Image.fromarray(rgba, mode="RGBA")

    # Downscale for speed + smaller payload
    img = img.resize((max(1, img.width // 2), max(1, img.height // 2)), resample=Image.BILINEAR)

    out = io.BytesIO()
    img.save(out, format="PNG", optimize=True)
    return out.getvalue()

async def get_radar_product() -> RadarProduct:
    global _cache, _cache_ts
    now = time.time()

    if _cache and (now - _cache_ts) < CACHE_SECONDS:
        return _cache

    gz = await fetch_latest_grib2_gz()
    grib2 = gzip.decompress(gz)

    dbz, valid_time = decode_grib2_to_dbz(grib2)
    png = dbz_to_png(dbz)

    prod = RadarProduct(
        png_bytes=png,
        fetched_at_unix=int(time.time()),
        bounds=CONUS_BOUNDS,
        valid_time=valid_time or "unknown",
    )
    _cache = prod
    _cache_ts = now
    return prod
