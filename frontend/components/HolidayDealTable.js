import { useState } from "react";

function formatDate(d) {
  if (!d) return "—";
  const s = typeof d === "string" ? d : d.isoformat?.() ?? String(d);
  return s.slice(0, 10);
}

function formatTime(mins) {
  if (mins == null) return "—";
  const h = Math.floor(mins / 60);
  const m = mins % 60;
  return m ? `${h}h ${m}m` : `${h}h`;
}

function rowKey(d) {
  return d.id != null ? String(d.id) : `${d.origin}-${d.destination}-${d.departure_date}`;
}

export default function HolidayDealTable({ deals, onSave, onRefresh, lastChecked }) {
  const [expandedId, setExpandedId] = useState(null);
  const [savingId, setSavingId] = useState(null);

  if (!deals?.length) {
    return null;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm border-collapse">
        <thead>
          <tr className="text-slate-400 border-b border-slate-700">
            <th className="text-left py-2 px-2 font-medium">Route</th>
            <th className="text-left py-2 px-2 font-medium">Cabin</th>
            <th className="text-right py-2 px-2 font-medium">Total (family)</th>
            <th className="text-right py-2 px-2 font-medium">Per person</th>
            <th className="text-left py-2 px-2 font-medium">Dates</th>
            <th className="text-center py-2 px-2 font-medium">Stops</th>
            <th className="text-left py-2 px-2 font-medium">Why</th>
            <th className="text-right py-2 px-2 font-medium">Score</th>
            <th className="text-right py-2 px-2 font-medium w-40">Actions</th>
          </tr>
        </thead>
        <tbody>
          {deals.map((d) => (
            <>
              <tr
                key={rowKey(d)}
                className="border-b border-slate-800/60 hover:bg-slate-800/30"
              >
                <td className="py-2 px-2">
                  <span className="font-medium text-slate-100">
                    {d.origin} → {d.destination}
                  </span>
                  {d.is_repositioning && (
                    <span className="ml-1 text-xs text-amber-400" title="Requires repositioning from Ireland">
                      ↗
                    </span>
                  )}
                  <div className="text-xs text-slate-500">{d.airline}</div>
                </td>
                <td className="py-2 px-2 text-slate-200">{d.cabin?.replace("_", " ")}</td>
                <td className="py-2 px-2 text-right font-semibold text-emerald-400">
                  {d.currency} {Math.round(d.total_price).toLocaleString()}
                </td>
                <td className="py-2 px-2 text-right text-slate-300">
                  {d.currency} {Math.round(d.price_per_person).toLocaleString()}
                </td>
                <td className="py-2 px-2 text-slate-300">
                  <div>{formatDate(d.departure_date)}</div>
                  <div className="text-xs text-slate-500">→ {formatDate(d.return_date)}</div>
                  {d.trip_length_days != null && (
                    <div className="text-xs text-slate-500">{d.trip_length_days} days</div>
                  )}
                </td>
                <td className="py-2 px-2 text-center">
                  {d.num_stops != null ? d.num_stops : "—"}
                </td>
                <td className="py-2 px-2 text-slate-300 max-w-[200px]">
                  <span className="line-clamp-2">{d.deal_reason || "—"}</span>
                </td>
                <td className="py-2 px-2 text-right">
                  <span className="text-emerald-300">
                    {d.usefulness_score != null
                      ? `${Math.round((d.usefulness_score ?? 0) * 100)}%`
                      : `${Math.round((d.deal_score ?? 0) * 100)}%`}
                  </span>
                </td>
                <td className="py-2 px-2 text-right">
                  <div className="flex items-center justify-end gap-1">
                    <a
                      href={d.booking_link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="px-2 py-1 rounded bg-emerald-600 text-white text-xs font-medium hover:bg-emerald-500"
                    >
                      Book
                    </a>
                    {onSave && (
                      <button
                        type="button"
                        onClick={() => {
                          setSavingId(rowKey(d));
                          onSave(d).finally(() => setSavingId(null));
                        }}
                        disabled={savingId !== null}
                        className="px-2 py-1 rounded bg-slate-600 text-slate-100 text-xs hover:bg-slate-500 disabled:opacity-50"
                      >
                        Save
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => setExpandedId(expandedId === rowKey(d) ? null : rowKey(d))}
                      className="px-2 py-1 rounded bg-slate-700 text-slate-300 text-xs hover:bg-slate-600"
                    >
                      {expandedId === rowKey(d) ? "−" : "+"}
                    </button>
                  </div>
                </td>
              </tr>
              {expandedId === rowKey(d) && (
                <tr key={`${rowKey(d)}-detail`} className="bg-slate-800/50 border-b border-slate-800">
                  <td colSpan={9} className="py-2 px-3 text-xs text-slate-400">
                    <div className="flex flex-wrap gap-4">
                      {d.routing_summary && <span>Routing: {d.routing_summary}</span>}
                      {d.journey_minutes != null && (
                        <span>Travel time: {formatTime(d.journey_minutes)}</span>
                      )}
                      {d.last_checked && (
                        <span>Last checked: {new Date(d.last_checked).toLocaleString()}</span>
                      )}
                      {d.fare_confidence && <span>Confidence: {d.fare_confidence}</span>}
                    </div>
                  </td>
                </tr>
              )}
            </>
          ))}
        </tbody>
      </table>
    </div>
  );
}
