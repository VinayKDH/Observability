import { AppShell, DataState, PageHeader } from "@/components/shared";

export default function CostsPage() {
  return (
    <AppShell>
      <PageHeader title="Costs" description="Observed model-step estimates with explicit completeness." />
      <DataState kind="unavailable" title="Cost unavailable" description="No live model usage or effective rate source is connected." />
    </AppShell>
  );
}
