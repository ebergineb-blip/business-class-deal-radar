export default function EmptyState({
  lastChecked,
  onRefresh,
  onRetry,
  onLoadSample,
  recentSaved = [],
  loadError = false,
  hasAnyDeals = false,
}) {
  const noDataYet = !loadError && !hasAnyDeals;
  return (
    <div className="p-6 bg-slate-900/50 border border-slate-800 rounded-lg text-center max-w-xl mx-auto">
      <h2 className="text-base font-semibold text-slate-200 mb-2">
        {loadError
          ? "Couldn’t load deals"
          : noDataYet
            ? "No fares in the database yet"
            : "No current fares match your filters"}
      </h2>
      {loadError ? (
        <p className="text-sm text-slate-400 mb-4">
          The backend may be starting or the database may need a moment. Check that the app is running and try again.
        </p>
      ) : noDataYet ? (
        <p className="text-sm text-slate-400 mb-4">
          Fares come from &quot;Refresh live fares&quot; (needs Amadeus API keys in .env) or you can load sample deals below to see how the table looks.
        </p>
      ) : (
        <p className="text-sm text-slate-400 mb-4">
          Try <strong>Holiday: Any</strong> to see all loaded fares, or broaden the other filters.
        </p>
      )}
      {lastChecked && !noDataYet ? (
        <p className="text-xs text-slate-500 mb-4">
          Last refreshed: {new Date(lastChecked).toLocaleString()}
        </p>
      ) : noDataYet ? (
        <p className="text-xs text-slate-500 mb-4">
          We check Ireland and feeder airports (London, Madrid, Amsterdam, Paris) for business and premium economy.
        </p>
      ) : null}
      <div className="flex items-center justify-center gap-2 flex-wrap">
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="px-4 py-2 rounded bg-slate-600 text-white text-sm font-medium hover:bg-slate-500"
          >
            Try again
          </button>
        )}
        {onLoadSample && noDataYet && (
          <button
            type="button"
            onClick={onLoadSample}
            className="px-4 py-2 rounded bg-amber-600 text-white text-sm font-medium hover:bg-amber-500"
          >
            Load sample deals
          </button>
        )}
        {onRefresh && (
          <button
            type="button"
            onClick={onRefresh}
            className="px-4 py-2 rounded bg-emerald-600 text-white text-sm font-medium hover:bg-emerald-500"
          >
            Refresh live fares
          </button>
        )}
      </div>
      {recentSaved?.length > 0 && (
        <div className="mt-6 pt-4 border-t border-slate-700 text-left">
          <p className="text-xs text-slate-400 mb-2">Your recent saved deals</p>
          <ul className="text-sm text-slate-300 space-y-1">
            {recentSaved.slice(0, 5).map((s) => (
              <li key={s.id}>
                {s.origin} → {s.destination} · {s.currency} {Math.round(s.total_price).toLocaleString()}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
