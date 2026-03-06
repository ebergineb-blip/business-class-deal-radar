export default function RouteHistoryChart({ history }) {
  if (!history) {
    return (
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 text-sm text-slate-500">
        No history loaded yet.
      </div>
    );
  }

  const { points, currency } = history;
  if (!points?.length) {
    return (
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 text-sm text-slate-500">
        No data for this route.
      </div>
    );
  }

  const width = 600;
  const height = 220;
  const padding = 30;

  const prices = points.map((p) => p.avg_price);
  const minPrice = Math.min(...prices);
  const maxPrice = Math.max(...prices);
  const xStep = (width - padding * 2) / Math.max(points.length - 1, 1);

  const scaleY = (price) => {
    if (maxPrice === minPrice) return height / 2;
    return (
      padding +
      ((height - padding * 2) * (maxPrice - price)) / (maxPrice - minPrice)
    );
  };

  const path = points
    .map((p, idx) => {
      const x = padding + xStep * idx;
      const y = scaleY(p.avg_price);
      return `${idx === 0 ? "M" : "L"} ${x} ${y}`;
    })
    .join(" ");

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
      <h2 className="text-sm font-semibold text-slate-100 mb-3">
        Price history · {currency}
      </h2>
      <svg width={width} height={height} className="w-full">
        <defs>
          <linearGradient id="lineGrad" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stopColor="#22c55e" stopOpacity="0.9" />
            <stop offset="100%" stopColor="#22c55e" stopOpacity="0.1" />
          </linearGradient>
        </defs>
        <rect
          x="0"
          y="0"
          width={width}
          height={height}
          fill="#020617"
          rx="8"
        />
        <path
          d={path}
          fill="none"
          stroke="url(#lineGrad)"
          strokeWidth="2"
          strokeLinecap="round"
        />
      </svg>
    </div>
  );
}

