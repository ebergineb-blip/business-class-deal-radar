import { useQuery, useQueryClient } from "@tanstack/react-query";
import Layout from "@/components/Layout";
import { fetchJson, deleteJson } from "@/services/api";

function formatDate(d) {
  if (!d) return "—";
  const s = typeof d === "string" ? d : String(d);
  return s.slice(0, 10);
}

export default function SavedPage() {
  const queryClient = useQueryClient();
  const { data: saved = [], isLoading } = useQuery({
    queryKey: ["saved-deals"],
    queryFn: () => fetchJson("/api/saved-deals"),
  });

  const handleDelete = async (id) => {
    if (!confirm("Remove this saved deal?")) return;
    await deleteJson(`/api/saved-deals/${id}`);
    queryClient.invalidateQueries({ queryKey: ["saved-deals"] });
  };

  return (
    <Layout>
      <div className="p-4">
        <h1 className="text-lg font-semibold text-slate-100 mb-1">Saved deals & history</h1>
        <p className="text-sm text-slate-400 mb-4">
          Deals you saved for comparison and booking. Track how fares change over time.
        </p>
        {isLoading && <p className="text-sm text-slate-500">Loading…</p>}
        {!isLoading && saved.length === 0 && (
          <div className="py-8 text-center text-slate-500 text-sm">
            No saved deals yet. Save deals from the Dashboard to see them here.
          </div>
        )}
        {!isLoading && saved.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse">
              <thead>
                <tr className="text-slate-400 border-b border-slate-700">
                  <th className="text-left py-2 px-2">Route</th>
                  <th className="text-left py-2 px-2">Cabin</th>
                  <th className="text-right py-2 px-2">Total</th>
                  <th className="text-left py-2 px-2">Dates</th>
                  <th className="text-left py-2 px-2">Saved</th>
                  <th className="text-right py-2 px-2">Actions</th>
                </tr>
              </thead>
              <tbody>
                {saved.map((s) => (
                  <tr key={s.id} className="border-b border-slate-800/60 hover:bg-slate-800/30">
                    <td className="py-2 px-2">
                      <span className="font-medium text-slate-100">
                        {s.origin} → {s.destination}
                      </span>
                      <div className="text-xs text-slate-500">{s.airline}</div>
                    </td>
                    <td className="py-2 px-2 text-slate-200">{s.cabin}</td>
                    <td className="py-2 px-2 text-right font-semibold text-emerald-400">
                      {s.currency} {Math.round(s.total_price).toLocaleString()}
                    </td>
                    <td className="py-2 px-2 text-slate-300">
                      {formatDate(s.departure_date)} → {formatDate(s.return_date)}
                    </td>
                    <td className="py-2 px-2 text-slate-500 text-xs">
                      {s.created_at ? new Date(s.created_at).toLocaleString() : "—"}
                    </td>
                    <td className="py-2 px-2 text-right">
                      {s.booking_link ? (
                        <a
                          href={s.booking_link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-emerald-400 hover:underline text-xs"
                        >
                          Book
                        </a>
                      ) : (
                        "—"
                      )}
                      <button
                        type="button"
                        onClick={() => handleDelete(s.id)}
                        className="ml-2 text-slate-500 hover:text-red-400 text-xs"
                      >
                        Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </Layout>
  );
}
