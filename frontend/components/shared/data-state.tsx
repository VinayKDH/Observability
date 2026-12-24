import type { ReactNode } from "react";

type DataStateProps = {
  kind: "loading" | "empty" | "unavailable" | "error" | "permission-denied";
  title: string;
  description?: string;
  action?: ReactNode;
};

export function DataState({ kind, title, description, action }: DataStateProps) {
  const role = kind === "loading" ? "status" : kind === "error" ? "alert" : undefined;

  return (
    <div role={role} className="rounded-lg border border-dashed border-line bg-surface-subtle p-5">
      <p className="text-sm font-semibold text-ink">{title}</p>
      {description && <p className="mt-1 text-sm leading-6 text-ink-muted">{description}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
