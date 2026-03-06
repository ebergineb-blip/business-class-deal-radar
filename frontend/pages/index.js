import { useState, useCallback } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import Layout from "@/components/Layout";
import HolidayFilters from "@/components/HolidayFilters";
import HolidayDealTable from "@/components/HolidayDealTable";
import EmptyState from "@/components/EmptyState";
import { fetchJson, postJson } from "@/services/api";

const defaultFilters = {
  family_size: 4,
  origin_group: "all",
};

export default function DashboardPage() {
  const queryClient = useQueryClient();
  const [filters, setFilters] = useState(defaultFilters);
  const [message, setMessage] = useState(null);

  const { data: holidayWindows = [] } = useQuery({
    queryKey: ["holiday-windows"],
    queryFn: () => fetchJson("/api/holiday-windows"),
  });

  const params = {
    family_size: filters.family_size ?? 4,
    origin_group: filters.origin_group || undefined,
    holiday_window_id: filters.holiday_window_id || undefined,
    cabin: filters.cabin || undefined,
    max_stops: filters.max_stops != null ? filters.max_stops : undefined,
  };

  const { data: deals = [], isLoading, isError, refetch } = useQuery({
    queryKey: ["deals", "holiday", params],
    queryFn: () => fetchJson("/api/deals/holiday", params),
  });

  const { data: scanStatus } = useQuery({
    queryKey: ["scan-status"],
    queryFn: () => fetchJson("/api/scan/status"),
  });

  const { data: savedDeals = [] } = useQuery({
    queryKey: ["saved-deals"],
    queryFn: () => fetchJson("/api/saved-deals"),
  });

  const { data: dealsStatus } = useQuery({
    queryKey: ["deals-status"],
    queryFn: () => fetchJson("/api/deals/status"),
  });

  const handleLoadSample = useCallback(async () => {
    setMessage(null);
    try {
      await postJson("/api/deals/seed-sample");
      setMessage("Sample deals added.");
      queryClient.invalidateQueries({ queryKey: ["deals"] });
      queryClient.invalidateQueries({ queryKey: ["deals-status"] });
      refetch();
      setTimeout(() => setMessage(null), 4000);
    } catch (e) {
      setMessage("Could not load sample deals.");
    }
  }, [queryClient, refetch]);

  const handleRefresh = useCallback(async () => {
    setMessage(null);
    try {
      await postJson("/api/scan");
      setMessage("Live fare refresh started. Results will appear in a few minutes.");
      setTimeout(() => setMessage(null), 6000);
      queryClient.invalidateQueries({ queryKey: ["scan-status"] });
      setTimeout(() => refetch(), 2000);
    } catch (e) {
      setMessage("Could not start refresh. Is the app running?");
    }
  }, [queryClient, refetch]);

  const handleSaveDeal = useCallback(
    async (d) => {
      await postJson("/api/saved-deals", {
        origin: d.origin,
        destination: d.destination,
        airline: d.airline,
        cabin: d.cabin,
        price_per_pax: d.price_per_person ?? d.price,
        family_size: d.family_size ?? 4,
        total_price: d.total_price,
        currency: d.currency ?? "EUR",
        departure_date: typeof d.departure_date === "string" ? d.departure_date.slice(0, 10) : d.departure_date,
        return_date: d.return_date ? (typeof d.return_date === "string" ? d.return_date.slice(0, 10) : d.return_date) : null,
        source_airport: d.origin,
        booking_link: d.booking_link,
        deal_reason: d.deal_reason,
        num_stops: d.num_stops ?? null,
        journey_minutes: d.journey_minutes ?? null,
      });
      queryClient.invalidateQueries({ queryKey: ["saved-deals"] });
      setMessage("Deal saved.");
      setTimeout(() => setMessage(null), 3000);
    },
    [queryClient]
  );

  return (
    <Layout>
      <div className="flex flex-col h-full">
        <header className="shrink-0 px-4 py-3 border-b border-slate-800 bg-slate-950/90">
          <h1 className="text-lg font-semibold text-slate-100">
            Best family flight deals from Ireland for upcoming school holidays
          </h1>
          <p className="text-sm text-slate-400 mt-0.5">
            Ranked by value for your family. Ireland and feeder airports (repositioning) included.
          </p>
          <div className="flex items-center gap-4 mt-2">
            <button
              type="button"
              onClick={handleRefresh}
              className="px-3 py-1.5 rounded bg-emerald-600 text-white text-sm font-medium hover:bg-emerald-500"
            >
              Refresh live fares
            </button>
            <button
              type="button"
              onClick={() => refetch()}
              className="px-3 py-1.5 rounded bg-slate-700 text-slate-200 text-sm font-medium hover:bg-slate-600"
            >
              Show best holiday deals
            </button>
            {scanStatus?.last_triggered && (
              <span className="text-xs text-slate-500">
                Last refreshed: {new Date(scanStatus.last_triggered).toLocaleString()}
              </span>
            )}
          </div>
          {message && (
            <p className="mt-2 text-sm text-emerald-300">{message}</p>
          )}
        </header>

        <HolidayFilters
          holidayWindows={holidayWindows}
          onApply={setFilters}
          initial={filters}
        />

        <div className="flex-1 overflow-auto px-4 py-3">
          {isLoading && (
            <p className="text-sm text-slate-500 py-4">Loading deals…</p>
          )}
          {!isLoading && (isError || deals.length === 0) && (
            <EmptyState
              lastChecked={scanStatus?.last_triggered}
              onRefresh={handleRefresh}
              onRetry={refetch}
              onLoadSample={handleLoadSample}
              recentSaved={savedDeals}
              loadError={isError}
              hasAnyDeals={dealsStatus?.has_any_deals === true}
            />
          )}
          {!isLoading && !isError && deals.length > 0 && (
            <HolidayDealTable
              deals={deals}
              onSave={handleSaveDeal}
              onRefresh={refetch}
              lastChecked={scanStatus?.last_triggered}
            />
          )}
        </div>
      </div>
    </Layout>
  );
}
