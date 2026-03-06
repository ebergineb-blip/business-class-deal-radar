import { useState } from "react";

export default function HolidayFilters({
  holidayWindows = [],
  onApply,
  initial = {},
}) {
  const [holidayWindowId, setHolidayWindowId] = useState(initial.holiday_window_id ?? "");
  const [familySize, setFamilySize] = useState(initial.family_size ?? 4);
  const [cabin, setCabin] = useState(initial.cabin ?? "");
  const [originGroup, setOriginGroup] = useState(initial.origin_group ?? "all");
  const [maxStops, setMaxStops] = useState(initial.max_stops ?? "");

  const handleApply = (e) => {
    e?.preventDefault();
    onApply({
      holiday_window_id: holidayWindowId || undefined,
      family_size: familySize,
      cabin: cabin || undefined,
      origin_group: originGroup,
      max_stops: maxStops ? parseInt(maxStops, 10) : undefined,
    });
  };

  return (
    <form
      onSubmit={handleApply}
      className="flex flex-wrap items-end gap-3 p-3 bg-slate-900/80 border-b border-slate-800 sticky top-0 z-10"
    >
      <div>
        <label className="block text-xs text-slate-400 mb-0.5">Holiday</label>
        <select
          value={holidayWindowId}
          onChange={(e) => setHolidayWindowId(e.target.value)}
          className="px-2 py-1.5 rounded bg-slate-950 border border-slate-700 text-slate-100 text-sm min-w-[160px]"
        >
          <option value="">Any</option>
          {holidayWindows.map((w) => (
            <option key={w.id} value={w.id}>
              {w.name} {w.year}
            </option>
          ))}
        </select>
      </div>
      <div>
        <label className="block text-xs text-slate-400 mb-0.5">Family size</label>
        <select
          value={familySize}
          onChange={(e) => setFamilySize(Number(e.target.value))}
          className="px-2 py-1.5 rounded bg-slate-950 border border-slate-700 text-slate-100 text-sm w-16"
        >
          {[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => (
            <option key={n} value={n}>{n}</option>
          ))}
        </select>
      </div>
      <div>
        <label className="block text-xs text-slate-400 mb-0.5">Cabin</label>
        <select
          value={cabin}
          onChange={(e) => setCabin(e.target.value)}
          className="px-2 py-1.5 rounded bg-slate-950 border border-slate-700 text-slate-100 text-sm min-w-[120px]"
        >
          <option value="">Any</option>
          <option value="BUSINESS">Business</option>
          <option value="PREMIUM">Premium economy</option>
        </select>
      </div>
      <div>
        <label className="block text-xs text-slate-400 mb-0.5">Origin</label>
        <select
          value={originGroup}
          onChange={(e) => setOriginGroup(e.target.value)}
          className="px-2 py-1.5 rounded bg-slate-950 border border-slate-700 text-slate-100 text-sm min-w-[120px]"
        >
          <option value="all">Ireland + feeder</option>
          <option value="ireland">Ireland only</option>
          <option value="feeder">Feeder (reposition)</option>
        </select>
      </div>
      <div>
        <label className="block text-xs text-slate-400 mb-0.5">Max stops</label>
        <select
          value={maxStops}
          onChange={(e) => setMaxStops(e.target.value)}
          className="px-2 py-1.5 rounded bg-slate-950 border border-slate-700 text-slate-100 text-sm w-16"
        >
          <option value="">Any</option>
          <option value="0">Direct</option>
          <option value="1">1</option>
          <option value="2">2</option>
        </select>
      </div>
      <button
        type="submit"
        className="px-3 py-1.5 rounded bg-emerald-600 text-white text-sm font-medium hover:bg-emerald-500"
      >
        Apply
      </button>
    </form>
  );
}
