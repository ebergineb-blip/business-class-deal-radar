import DealSearch from "@/components/DealSearch";

export default function IrelandPage() {
  return (
    <DealSearch
      apiPath="/api/deals/ireland"
      title="Ireland Departure Deals"
      subtitle="Business class deals departing Dublin, Cork, Shannon, and Belfast. Use filters and Search, or run a scan / load demo with one click."
      tableTitle="Cheapest business class from Ireland"
      irelandOnly={true}
    />
  );
}
