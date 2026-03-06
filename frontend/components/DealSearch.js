import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import Layout from "@/components/Layout";
import DealTable from "@/components/DealTable";
import { fetchJson, postJson } from "@/services/api";

const ORIGIN_OPTIONS = [
  { value: "", label: "Any origin" },
  { value: "DUB", label: "Dublin (DUB)" },
  { value: "ORK", label: "Cork (ORK)" },
  { value: "SNN", label: "Shannon (SNN)" },
  { value: "BFS", label: "Belfast (BFS)" },
  { value: "LHR", label: "London (LHR)" },
  { value: "CDG", label: "Paris (CDG)" },
  { value: "AMS", label: "Amsterdam (AMS)" },
  { value: "FRA", label: "Frankfurt (FRA)" },
  { value: "MAD", label: "Madrid (MAD)" },
];

const IRELAND_ORIGIN_OPTIONS = [
  { value: "", label: "Any (Ireland)" },
  { value: "DUB", label: "Dublin (DUB)" },
  { value: "ORK", label: "Cork (ORK)" },
  { value: "SNN", label: "Shannon (SNN)" },
  { value: "BFS", label: "Belfast (BFS)" },
];

const DESTINATION_OPTIONS = [
  { value: "", label: "Any destination" },
  { value: "JFK", label: "New York (JFK)" },
  { value: "BOS", label: "Boston (BOS)" },
  { value: "LAX", label: "Los Angeles (LAX)" },
  { value: "SFO", label: "San Francisco (SFO)" },
  { value: "LHR", label: "London (LHR)" },
  { value: "CDG", label: "Paris (CDG)" },
  { value: "DXB", label: "Dubai (DXB)" },
  { value: "SIN", label: "Singapore (SIN)" },
  { value: "BKK", label: "Bangkok (BKK)" },
  { value: "NRT", label: "Tokyo Narita (NRT)" },
  { value: "SYD", label: "Sydney (SYD)" },
];

export default function DealSearch({
  apiPath,
  title,
  subtitle,
  tableTitle,
  irelandOnly = false,
}) {
  const queryClient = useQueryClient();
  const [message, setMessage] = useState(null);

  const [formOrigin, setFormOrigin] = useState("");
  const [formDestination, setFormDestination] = useState("");
  const [formDateFrom, setFormDateFrom] = useState("");
  const [formDateTo, setFormDateTo] = useState("");

  const [appliedOrigin, setAppliedOrigin] = useState("");
  const [appliedDestination, setAppliedDestination] = useState("");
  const [appliedDateFrom, setAppliedDateFrom] = useState("");
  const [appliedDateTo, setAppliedDateTo] = useState("");

  const params = {};
  if (appliedOrigin) params.origin = appliedOrigin;
  if (appliedDestination) params.destination = appliedDestination;
  if (appliedDateFrom) params.date_from = appliedDateFrom;
  if (appliedDateTo) params.date_to = appliedDateTo;

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["deals", apiPath, appliedOrigin, appliedDestination, appliedDateFrom, appliedDateTo],
    queryFn: () => fetchJson(apiPath, params),
  });

  const handleSearch = (e) => {
    e?.preventDefault();
    setAppliedOrigin(formOrigin);
    setAppliedDestination(formDestination);
    setAppliedDateFrom(formDateFrom);
    setAppliedDateTo(formDateTo);
  };

  const handleRunScan = async () => {
    setMessage(null);
    try {
      await postJson("/api/scan");
      setMessage("Scan started. New deals will appear in a few minutes.");
      setTimeout(() => setMessage(null), 8000);
    } catch (err) {
      setMessage("Failed to start scan. Is the backend running?");
    }
  };

  const handleLoadDemo = async () => {
    setMessage(null);
    try {
      await postJson("/api/demo/seed");
      setMessage("Demo deals added. Refreshing…");
      await queryClient.invalidateQueries({ queryKey: ["deals"] });
      refetch();
      setMessage("Demo deals loaded.");
      setTimeout(() => setMessage(null), 5000);
    } catch (err) {
      setMessage("Failed to load demo deals.");
    }
  };

  const originOptions = irelandOnly ? IRELAND_ORIGIN_OPTIONS : ORIGIN_OPTIONS;

  return (
    <Layout>
      <div className="space-y-4">
        <h1 className="text-lg font-semibold text-slate-100">{title}</h1>
        <p className="text-sm text-slate-400">{subtitle}</p>

        <form
          onSubmit={handleSearch}
          className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-4"
        >
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs text-slate-400 mb-1">Origin</label>
              <select
                value={formOrigin}
                onChange={(e) => setFormOrigin(e.target.value)}
                className="w-full px-3 py-2 rounded-md bg-slate-950 border border-slate-700 text-slate-100 text-sm"
              >
                {originOptions.map((o) => (
                  <option key={o.value || "any"} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Destination</label>
              <select
                value={formDestination}
                onChange={(e) => setFormDestination(e.target.value)}
                className="w-full px-3 py-2 rounded-md bg-slate-950 border border-slate-700 text-slate-100 text-sm"
              >
                {DESTINATION_OPTIONS.map((o) => (
                  <option key={o.value || "any"} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Depart from</label>
              <input
                type="date"
                value={formDateFrom}
                onChange={(e) => setFormDateFrom(e.target.value)}
                className="w-full px-3 py-2 rounded-md bg-slate-950 border border-slate-700 text-slate-100 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Depart by</label>
              <input
                type="date"
                value={formDateTo}
                onChange={(e) => setFormDateTo(e.target.value)}
                className="w-full px-3 py-2 rounded-md bg-slate-950 border border-slate-700 text-slate-100 text-sm"
              />
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <button
              type="submit"
              className="px-4 py-2 rounded-md bg-emerald-600 text-white font-medium hover:bg-emerald-500 transition"
            >
              Search
            </button>
            <button
              type="button"
              onClick={handleRunScan}
              className="px-4 py-2 rounded-md bg-slate-700 text-slate-100 font-medium hover:bg-slate-600 transition"
            >
              Run scan (live data)
            </button>
            <button
              type="button"
              onClick={handleLoadDemo}
              className="px-4 py-2 rounded-md bg-slate-700 text-slate-100 font-medium hover:bg-slate-600 transition"
            >
              Load demo deals
            </button>
          </div>
        </form>

        {message && (
          <div className="px-4 py-2 rounded-lg bg-emerald-900/50 text-emerald-200 text-sm">
            {message}
          </div>
        )}

        {isLoading && (
          <div className="text-sm text-slate-500">Loading deals…</div>
        )}
        {isError && (
          <div className="text-sm text-red-400">
            Failed to load deals. Check that the backend is running.
          </div>
        )}
        {data && (
          <DealTable deals={data} title={tableTitle} />
        )}
      </div>
    </Layout>
  );
}
