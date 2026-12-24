import { AppShell, DataState, PageHeader } from "@/components/shared";

export default function TracesPage() {
  return (
    <AppShell>
      <PageHeader title="Traces" description="Open a trace by execution identity after telemetry is stored." />
      <DataState kind="empty" title="No trace selected" description="Trace data is not fabricated or inferred." />
    </AppShell>
  );
}
