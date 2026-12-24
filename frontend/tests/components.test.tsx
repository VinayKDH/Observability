import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AppShell } from "../components/shared/app-shell";
import { Button } from "../components/shared/button";
import { ChartFrame } from "../components/shared/chart-frame";
import { DataTable } from "../components/shared/data-table";
import { Disclosure } from "../components/shared/disclosure";
import { MetricCard } from "../components/shared/metric-card";
import { PageHeader } from "../components/shared/page-header";
import { StatusBadge } from "../components/shared/status-badge";

afterEach(cleanup);

describe("presentation primitives", () => {
  it("renders a persistent application shell and page heading", () => {
    render(
      <AppShell>
        <PageHeader title="Overview" description="No live data is connected." />
      </AppShell>,
    );
    expect(screen.getByRole("navigation", { name: "Primary navigation" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Overview", level: 1 })).toBeTruthy();
  });

  it("renders an explicit empty table state", () => {
    render(
      <DataTable
        caption="Agents"
        columns={[{ key: "name", label: "Name" }]}
        rows={[]}
      />,
    );
    expect(screen.getByText("No matching records")).toBeTruthy();
  });
  it("distinguishes an unavailable metric from a measured zero", () => {
    const { rerender } = render(<MetricCard label="Estimate" value={null} unit="USD" />);
    expect(screen.getByText("Unavailable")).toBeTruthy();

    rerender(<MetricCard label="Estimate" value="0" unit="USD" />);
    expect(screen.queryByText("Unavailable")).toBeNull();
    expect(screen.getByText("0", { exact: false }).textContent).toContain("USD");
  });

  it("exposes the disclosure state and toggles its controlled content", async () => {
    const user = userEvent.setup();
    render(<Disclosure label="Details">Evidence content</Disclosure>);

    const button = screen.getByRole("button", { name: "Details" });
    const content = screen.getByText("Evidence content");
    expect(button.getAttribute("aria-expanded")).toBe("false");
    expect(button.getAttribute("aria-controls")).toBe(content.id);
    expect(content.hidden).toBe(true);

    await user.click(button);
    expect(button.getAttribute("aria-expanded")).toBe("true");
    expect(content.hidden).toBe(false);
  });

  it("prevents activation while a button is busy", async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();
    render(<Button busy onClick={onClick}>Save</Button>);

    const button = screen.getByRole<HTMLButtonElement>("button", { name: "Save" });
    expect(button.disabled).toBe(true);
    expect(button.getAttribute("aria-busy")).toBe("true");
    await user.click(button);
    expect(onClick).not.toHaveBeenCalled();
  });

  it("exposes status as text instead of color alone", () => {
    render(<StatusBadge status="partial" />);
    expect(screen.getByText("Partial")).toBeTruthy();
  });
});

describe("ChartFrame", () => {
  it("renders an empty state without inventing data", () => {
    render(
      <ChartFrame
        title="Example"
        unit="units"
        windowLabel="No window"
        completeness="Unavailable"
        source="provided"
        data={[]}
      />,
    );
    expect(screen.getByText("No data points")).toBeTruthy();
    expect(screen.queryByRole("table")).toBeNull();
  });

  it("labels demo data and provides every value in an accessible table", () => {
    render(
      <ChartFrame
        title="Example"
        unit="units"
        windowLabel="Example period"
        completeness="Partial"
        source="demo"
        data={[
          { label: "First", value: 0 },
          { label: "Second", value: null },
        ]}
      />,
    );

    expect(screen.getByText("Demo data")).toBeTruthy();
    const table = screen.getByRole("table", { name: "Example data (units)" });
    expect(table.textContent).toContain("First");
    expect(table.textContent).toContain("0");
    expect(table.textContent).toContain("Second");
    expect(table.textContent).toContain("Unavailable");
  });

  it("shows unavailable values without drawing a zero chart", () => {
    const { container } = render(
      <ChartFrame
        title="Example"
        unit="units"
        windowLabel="Example period"
        completeness="Unavailable"
        source="demo"
        data={[{ label: "First", value: null }]}
      />,
    );
    expect(screen.getByText("No measured values")).toBeTruthy();
    expect(screen.getByRole("table").textContent).toContain("Unavailable");
    expect(container.querySelector(".recharts-wrapper")).toBeNull();
  });

  it("rejects non-finite chart values instead of displaying them as data", () => {
    expect(() =>
      render(
        <ChartFrame
          title="Example"
          unit="units"
          windowLabel="Example period"
          completeness="Complete"
          source="demo"
          data={[{ label: "Invalid", value: Number.NaN }]}
        />,
      ),
    ).toThrow("Chart values must be finite numbers or null.");
  });
});
