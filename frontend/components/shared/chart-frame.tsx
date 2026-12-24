"use client";

import { CartesianGrid, Line, LineChart, ResponsiveContainer, XAxis, YAxis } from "recharts";
import { Card } from "./card";
import { DataState } from "./data-state";

type ChartPoint = {
  label: string;
  value: number | null;
};

type ChartFrameProps = {
  title: string;
  unit: string;
  windowLabel: string;
  completeness: string;
  source: "provided" | "demo";
  data: readonly ChartPoint[];
};

export function ChartFrame({
  title,
  unit,
  windowLabel,
  completeness,
  source,
  data,
}: ChartFrameProps) {
  if (data.some((point) => point.value !== null && !Number.isFinite(point.value))) {
    throw new Error("Chart values must be finite numbers or null.");
  }

  const hasValues = data.some((point) => point.value !== null);

  return (
    <Card>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-ink">{title}</h2>
          <p className="mt-1 text-sm text-ink-muted">{windowLabel} · {completeness}</p>
        </div>
        {source === "demo" && (
          <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-semibold text-caution">
            Demo data
          </span>
        )}
      </div>
      {data.length === 0 ? (
        <div className="mt-5">
          <DataState kind="empty" title="No data points" />
        </div>
      ) : (
        <>
          {hasValues ? (
            <div aria-hidden="true" className="mt-6 h-60 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={[...data]} accessibilityLayer={false}>
                  <CartesianGrid stroke="#e2e8f0" vertical={false} />
                  <XAxis dataKey="label" tick={{ fill: "#475569", fontSize: 12 }} />
                  <YAxis tick={{ fill: "#475569", fontSize: 12 }} />
                  <Line
                    type="linear"
                    dataKey="value"
                    stroke="#1d4ed8"
                    strokeWidth={2}
                    connectNulls={false}
                    isAnimationActive={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="mt-5">
              <DataState kind="unavailable" title="No measured values" />
            </div>
          )}
          <div className="mt-5 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <caption className="mb-2 text-left font-semibold text-ink">
                {title} data ({unit})
              </caption>
              <thead className="border-b border-line text-ink-muted">
                <tr>
                  <th scope="col" className="py-2 pr-4">Time or category</th>
                  <th scope="col" className="py-2">Value</th>
                </tr>
              </thead>
              <tbody>
                {data.map((point, index) => (
                  <tr key={`${index}-${point.label}`} className="border-b border-slate-100">
                    <th scope="row" className="py-2 pr-4 font-medium">{point.label}</th>
                    <td className="py-2 tabular-nums">
                      {point.value === null ? "Unavailable" : point.value}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </Card>
  );
}
