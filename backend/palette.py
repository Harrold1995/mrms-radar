import numpy as np

BINS = np.array([-10, 0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70], dtype=float)

COLORS = np.array([
    (0, 0, 0, 0),        # < -10 transparent
    (120, 120, 120, 80), # 0
    (0, 180, 255, 140),  # 5
    (0, 220, 255, 170),  # 10
    (0, 255, 160, 190),  # 15
    (0, 255, 0, 210),    # 20
    (180, 255, 0, 220),  # 25
    (255, 255, 0, 230),  # 30
    (255, 200, 0, 235),  # 35
    (255, 140, 0, 240),  # 40
    (255, 0, 0, 245),    # 45
    (220, 0, 0, 250),    # 50
    (200, 0, 200, 250),  # 55
    (255, 0, 255, 250),  # 60
    (255, 255, 255, 255) # 65+
], dtype=np.uint8)

def to_rgba(dbz: np.ndarray) -> np.ndarray:
    h, w = dbz.shape
    rgba = np.zeros((h, w, 4), dtype=np.uint8)

    valid = np.isfinite(dbz)
    if not np.any(valid):
        return rgba

    idx = np.digitize(dbz[valid], BINS, right=False) - 1
    idx = np.clip(idx, 0, len(COLORS) - 1)
    rgba[valid] = COLORS[idx]
    return rgba
