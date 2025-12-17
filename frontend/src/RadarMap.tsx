import { MapContainer, TileLayer, ImageOverlay } from "react-leaflet";
import "leaflet/dist/leaflet.css";

type Bounds = { south: number; west: number; north: number; east: number };

export function RadarMap(props: { overlayUrl: string; bounds: Bounds; opacity: number }) {
  const b: [[number, number], [number, number]] = [
    [props.bounds.south, props.bounds.west],
    [props.bounds.north, props.bounds.east],
  ];

  return (
    <MapContainer center={[39.5, -98.35]} zoom={4} style={{ height: "70vh", width: "100%", borderRadius: 16 }}>
      <TileLayer
        attribution='&copy; OpenStreetMap contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <ImageOverlay url={props.overlayUrl} bounds={b} opacity={props.opacity} />
    </MapContainer>
  );
}
