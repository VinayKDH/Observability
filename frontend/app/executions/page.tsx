import { AppShell, DataState, PageHeader } from "@/components/shared";

export default function ExecutionsPage() {
  return (
    <AppShell>
      <PageHeader title="Executions" description="Completed agent executions for the selected tenant and time window." />
      <DataState kind="empty" title="No execution data connected" description="Execution records appear after authorized telemetry ingestion." />
    </AppShell>
  );
}
