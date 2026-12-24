type Status = "success" | "error" | "unknown" | "partial" | "incomplete" | "unavailable";

const statuses: Record<Status, { label: string; className: string }> = {
  success: { label: "Success", className: "bg-green-50 text-positive" },
  error: { label: "Error", className: "bg-red-50 text-negative" },
  unknown: { label: "Unknown", className: "bg-slate-100 text-ink-muted" },
  partial: { label: "Partial", className: "bg-amber-50 text-caution" },
  incomplete: { label: "Incomplete", className: "bg-amber-50 text-caution" },
  unavailable: { label: "Unavailable", className: "bg-slate-100 text-ink-muted" },
};

export function StatusBadge({ status }: { status: Status }) {
  const { label, className } = statuses[status];

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${className}`}
    >
      <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-current" />
      {label}
    </span>
  );
}
