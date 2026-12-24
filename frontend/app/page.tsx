import { AppShell, Card, DataState, Disclosure, MetricCard, PageHeader } from "@/components/shared";

export default function Home() {
  return (
    <AppShell>
      <PageHeader
        title="Overview"
        description="A reusable interface foundation for evidence-first agent observability. Product workflows and live telemetry are not connected."
      />

      <div className="grid gap-5 md:grid-cols-[1.4fr_1fr]">
        <Card>
          <p className="text-xs font-semibold tracking-widest text-accent uppercase">Foundation</p>
          <h2 className="mt-3 text-xl font-semibold tracking-tight">Built around clear states</h2>
          <p className="mt-3 text-sm leading-6 text-ink-muted">
            Components distinguish missing information from measured values and leave
            authorization and data access to the application.
          </p>
          <div className="mt-6">
            <Disclosure label="What is included">
              Presentation primitives for cards, status, data states, metrics,
              disclosures, buttons, and charts with a text alternative.
            </Disclosure>
          </div>
        </Card>
        <MetricCard
          label="Operational data"
          value={null}
          note="No telemetry is connected in this foundation."
        />
      </div>
      <div className="mt-5">
        <DataState
          kind="empty"
          title="No operational data displayed"
          description="This page is a component foundation, not a monitoring dashboard."
        />
      </div>
    </AppShell>
  );
}
