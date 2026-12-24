import { AppShell, DataState, PageHeader } from "@/components/shared";

export default function AnalyticsPage() {
  return (
    <AppShell>
      <PageHeader title="Analytics" description="Performance and observed behavior require live tenant evidence." />
      <DataState kind="empty" title="No analytics window" description="Select an approved agent and UTC window in the integrated application." />
    </AppShell>
  );
}
