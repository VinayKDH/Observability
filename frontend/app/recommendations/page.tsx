import { AppShell, DataState, PageHeader } from "@/components/shared";

export default function RecommendationsPage() {
  return (
    <AppShell>
      <PageHeader title="Recommendations" description="Evidence-linked repeated-failure findings, if the MVP rule qualifies." />
      <DataState kind="empty" title="No active findings" description="No finding is inferred without tenant, agent and qualifying execution evidence." />
    </AppShell>
  );
}
