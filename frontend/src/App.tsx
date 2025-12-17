import { useEffect, useMemo, useState } from "react";
import { RadarMap } from "./RadarMap";
import "./index.css";

type Latest = {
  fetched_at_unix: number;
  valid_time: string;
  bounds: { south: number; west: number; north: number; east: number };
  overlay_url: string;
};

export default function App() {
  const [latest, setLatest] = useState<Latest | null>(null);
  const [opacity, setOpacity] = useState(0.75);
  const [loading, setLoading] = useState(false);

  async function refresh() {
    setLoading(true);
    try {
      const r = await fetch("/api/latest");
      const j = (await r.json()) as Latest;
      setLatest(j);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 120000);
    return () => clearInterval(id);
  }, []);

  const fetchedLabel = useMemo(() => {
    if (!latest) return "—";
    return new Date(latest.fetched_at_unix * 1000).toLocaleString();
  }, [latest]);

  return (
    <div className="page">
      <header className="header">
        <div>
          <div className="title">MRMS Radar — Reflectivity @ Lowest Altitude (RALA)</div>
          <div className="subtitle">Live MRMS “.latest” GRIB2 → your backend generates overlay PNG</div>
        </div>

        <div className="controls">
          <button className="btn" onClick={refresh} disabled={loading}>
            {loading ? "Refreshing…" : "Refresh"}
          </button>

          <div className="pill">
            <div className="pillLabel">Fetched</div>
            <div className="pillValue">{fetchedLabel}</div>
          </div>
        </div>
      </header>

      <main className="card">
        {latest ? (
          <>
            <RadarMap overlayUrl={latest.overlay_url} bounds={latest.bounds} opacity={opacity} />
            <div className="bottomBar">
              <label className="sliderRow">
                <span>Overlay opacity</span>
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.05}
                  value={opacity}
                  onChange={(e) => setOpacity(parseFloat(e.target.value))}
                />
                <span className="mono">{opacity.toFixed(2)}</span>
              </label>

              <div className="meta mono">MRMS valid_time: {latest.valid_time}</div>
            </div>
          </>
        ) : (
          <div className="loading">Loading radar…</div>
        )}
      </main>

      <footer className="footer">Refresh after a few minutes — fetched timestamp should change.</footer>
    </div>
  );
}
