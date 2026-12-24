import type { ReactNode } from "react";

type Column = {
  key: string;
  label: string;
};

type DataTableProps = {
  caption: string;
  columns: Column[];
  rows: Array<Record<string, ReactNode>>;
  emptyTitle?: string;
  emptyDescription?: string;
};

export function DataTable({
  caption,
  columns,
  rows,
  emptyTitle = "No matching records",
  emptyDescription = "No records are available for the current view.",
}: DataTableProps) {
  if (rows.length === 0) {
    return (
      <div className="rounded-lg border border-line bg-surface p-5">
        <h2 className="text-sm font-semibold text-ink">{emptyTitle}</h2>
        <p className="mt-1 text-sm text-ink-muted">{emptyDescription}</p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-line bg-surface">
      <table className="min-w-full border-collapse text-left text-sm">
        <caption className="sr-only">{caption}</caption>
        <thead className="bg-surface-subtle">
          <tr>
            {columns.map((column) => (
              <th key={column.key} scope="col" className="border-b border-line px-4 py-3 font-semibold text-ink">
                {column.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, rowIndex) => (
            <tr key={rowIndex} className="border-b border-line last:border-b-0">
              {columns.map((column) => (
                <td key={column.key} className="px-4 py-3 text-ink-muted">
                  {row[column.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
