import { useQuery } from "@tanstack/react-query";
import Layout from "@/components/Layout";
import MapView from "@/components/MapView";
import { fetchJson } from "@/services/api";

export default function MapPage() {
  const dealsQuery = useQuery({
    queryKey: ["deals", "global"],
    queryFn: () => fetchJson("/api/deals")
  });

  const airportsQuery = useQuery({
    queryKey: ["airports"],
    queryFn: () => fetchJson("/api/airports")
  });

  const airportsByCode = {};
  if (airportsQuery.data) {
    for (const a of airportsQuery.data) {
      airportsByCode[a.iata_code] = a;
    }
  }

  return (
    <Layout>
      <div className="space-y-4">
        <h1 className="text-lg font-semibold text-slate-100">Map View</h1>
        <p className="text-sm text-slate-400">
          Visualize cached business class deals as global routes.
        </p>
        {dealsQuery.isLoading && (
          <div className="text-sm text-slate-500">Loading deals…</div>
        )}
        {dealsQuery.isError && (
          <div className="text-sm text-red-400">
            Failed to load deals. Check backend connectivity.
          </div>
        )}
        {airportsQuery.isLoading && (
          <div className="text-sm text-slate-500">Loading airports…</div>
        )}
        {airportsQuery.isError && (
          <div className="text-sm text-red-400">
            Failed to load airports. Check backend connectivity.
          </div>
        )}
        {dealsQuery.data && (
          <MapView deals={dealsQuery.data} airportsByCode={airportsByCode} />
        )}
      </div>
    </Layout>
  );
}

