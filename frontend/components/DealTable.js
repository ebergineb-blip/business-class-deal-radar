export default function DealTable({ deals, title }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-sm font-semibold text-slate-100">{title}</h2>
        <span className="text-xs text-slate-500">{deals?.length || 0} deals</span>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-xs">
          <thead>
            <tr className="text-slate-400 border-b border-slate-800">
              <th className="py-2 pr-4 text-left">Route</th>
              <th className="py-2 pr-4 text-left">Airline</th>
              <th className="py-2 pr-4 text-right">Price</th>
              <th className="py-2 pr-4 text-left">Dates</th>
              <th className="py-2 pr-4 text-right">Deal score</th>
              <th className="py-2 pr-4 text-left">Class</th>
            </tr>
          </thead>
          <tbody>
            {deals?.map((d, idx) => (
              <tr key={idx} className="border-b border-slate-800/60 last:border-b-0">
                <td className="py-2 pr-4 whitespace-nowrap">
                  <span className="font-medium text-slate-100">
                    {d.origin} → {d.destination}
                  </span>
                </td>
                <td className="py-2 pr-4 text-slate-200">{d.airline}</td>
                <td className="py-2 pr-4 text-right font-semibold text-emerald-400">
                  {d.currency} {Math.round(d.price).toLocaleString()}
                </td>
                <td className="py-2 pr-4 text-slate-300">
                  <div>{d.departure_date}</div>
                  {d.return_date && <div className="text-slate-500 text-[10px]">to {d.return_date}</div>}
                </td>
                <td className="py-2 pr-4 text-right text-emerald-300">
                  {(d.deal_score * 100).toFixed(0)}%
                </td>
                <td className="py-2 pr-4">
                  <span className="inline-flex items-center rounded-full bg-slate-800 px-2 py-0.5 text-[10px] uppercase tracking-wide text-slate-200">
                    {d.classification}
                  </span>
                </td>
              </tr>
            ))}
            {!deals?.length && (
              <tr>
                <td colSpan={6} className="py-4 text-center text-slate-500">
                  No deals cached yet. Kick off a scan from the backend or wait for the worker.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

