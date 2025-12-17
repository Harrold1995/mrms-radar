from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from mrms import get_radar_product

app = FastAPI()

# If you deploy frontend separately, keep CORS. For single-service, it's fine either way.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health():
    return {"ok": True}

@app.get("/api/latest")
async def latest():
    prod = await get_radar_product()
    return {
        "fetched_at_unix": prod.fetched_at_unix,
        "valid_time": prod.valid_time,
        "bounds": prod.bounds,
        "overlay_url": f"/api/overlay.png?ts={prod.fetched_at_unix}",
    }

@app.get("/api/overlay.png")
async def overlay_png():
    prod = await get_radar_product()
    return Response(content=prod.png_bytes, media_type="image/png")

# Serve React build (copied into backend/static by Dockerfile)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
