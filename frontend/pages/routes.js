import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import Layout from "@/components/Layout";
import RouteHistoryChart from "@/components/RouteHistoryChart";
import { fetchJson } from "@/services/api";

export default function RoutesPage() {
  const [origin, setOrigin] = useState("DUB");
  const [destination, setDestination] = useState("JFK");
  const [submitted, setSubmitted] = useState({ origin: "DUB", destination: "JFK" });

  const historyQuery = useQuery({
    queryKey: ["history", submitted.origin, submitted.destination],
    queryFn: () =>
      fetchJson(
        `/api/history?origin=${submitted.origin}&destination=${submitted.destination}`
      ),
    enabled: !!submitted.origin && !!submitted.destination
  });

  const onSubmit = (e) => {
    e.preventDefault();
    setSubmitted({ origin: origin.toUpperCase(), destination: destination.toUpperCase() });
  };

  return (
    <Layout>
      <div className="space-y-4">
        <h1 className="text-lg font-semibold text-slate-100">
          Route Explorer
        </h1>
        <p className="text-sm text-slate-400">
          Inspect historical pricing for specific business class routes.
        </p>
        <form
          onSubmit={onSubmit}
          className="flex flex-wrap items-end gap-3 bg-slate-900 border border-slate-800 rounded-xl p-4 text-sm"
        >
          <div>
            <label className="block text-xs text-slate-400 mb-1">
              Origin (IATA)
            </label>
            <input
              value={origin}
              onChange={(e) => setOrigin(e.target.value)}
              className="px-2 py-1 rounded-md bg-slate-950 border border-slate-700 text-slate-100 text-sm w-24"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">
              Destination (IATA)
            </label>
            <input
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
              className="px-2 py-1 rounded-md bg-slate-950 border border-slate-700 text-slate-100 text-sm w-24"
            />
          </div>
          <button
            type="submit"
            className="px-3 py-1.5 rounded-md bg-emerald-500 text-slate-950 font-medium hover:bg-emerald-400 transition"
          >
            Load history
          </button>
          {historyQuery.isLoading && (
            <span className="text-xs text-slate-500 ml-2">
              Loading history…
            </span>
          )}
          {historyQuery.isError && (
            <span className="text-xs text-red-400 ml-2">
              No data or backend error for this route.
            </span>
          )}
        </form>

        <RouteHistoryChart history={historyQuery.data} />
      </div>
    </Layout>
  );
}

