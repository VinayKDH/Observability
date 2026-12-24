import { Card } from "./card";

type MetricCardProps = {
  label: string;
  value: string | null;
  unit?: string;
  note?: string;
  latestIngestion?: string;
};

export function MetricCard({ label, value, unit, note, latestIngestion }: MetricCardProps) {
  return (
    <Card>
      <p className="text-sm font-medium text-ink-muted">{label}</p>
      <p className="mt-4 text-3xl font-semibold tracking-tight text-ink tabular-nums">
        {value === null ? "Unavailable" : value}
        {value !== null && unit && <span className="ml-1 text-base font-medium text-ink-muted">{unit}</span>}
      </p>
      {note && <p className="mt-2 text-sm leading-6 text-ink-muted">{note}</p>}
      {latestIngestion && (
        <p className="mt-4 text-xs leading-5 text-ink-muted">
          Latest represented ingestion: {latestIngestion}
        </p>
      )}
    </Card>
  );
}
