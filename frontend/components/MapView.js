import dynamic from "next/dynamic";
import { useMemo } from "react";

const MapContainer = dynamic(
  () => import("react-leaflet").then((m) => m.MapContainer),
  { ssr: false }
);
const TileLayer = dynamic(
  () => import("react-leaflet").then((m) => m.TileLayer),
  { ssr: false }
);
const Polyline = dynamic(
  () => import("react-leaflet").then((m) => m.Polyline),
  { ssr: false }
);

export default function MapView({ deals, airportsByCode }) {
  const polylines = useMemo(() => {
    if (!deals || !airportsByCode) return [];
    return deals
      .map((d) => {
        const o = airportsByCode[d.origin];
        const dest = airportsByCode[d.destination];
        if (!o || !dest) return null;
        return [
          [o.latitude, o.longitude],
          [dest.latitude, dest.longitude],
        ];
      })
      .filter(Boolean);
  }, [deals, airportsByCode]);

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-3 h-[480px]">
      <h2 className="text-sm font-semibold text-slate-100 mb-2">Global deal map</h2>
      <div className="h-full rounded-lg overflow-hidden">
        <MapContainer
          center={[30, 10]}
          zoom={2}
          scrollWheelZoom={false}
          className="h-full w-full"
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {polylines.map((coords, idx) => (
            <Polyline
              key={idx}
              positions={coords}
              pathOptions={{ color: "#22c55e", weight: 2, opacity: 0.7 }}
            />
          ))}
        </MapContainer>
      </div>
    </div>
  );
}

