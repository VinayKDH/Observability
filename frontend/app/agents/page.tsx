"use client";

import { useEffect, useState } from "react";
import { AppShell, DataState, DataTable, PageHeader } from "@/components/shared";
import { apiBaseUrl, localApiHeaders } from "@/lib/api";

type Agent = { id: string; name: string; owner: string; state: string };

export default function AgentsPage() {
  const [agents, setAgents] = useState<Agent[] | null>(null);
  const [error, setError] = useState(false);

  async function load() {
    setError(false);
    try {
      const response = await fetch(`${apiBaseUrl}/api/v1/tenants/tenant-a/agents`, {
        headers: localApiHeaders,
        cache: "no-store",
      });
      if (!response.ok) throw new Error("load_failed");
      const data = (await response.json()) as { items: Agent[] };
      setAgents(data.items);
    } catch {
      setAgents(null);
      setError(true);
    }
  }

  useEffect(() => {
    void load();
  }, []);

  return (
    <AppShell>
      <PageHeader title="Agents" description="Tenant-scoped registered agent identities." />
      {error ? (
        <DataState kind="error" title="Agent registry unavailable" description="The backend could not be reached or authorization failed." />
      ) : agents === null ? (
        <DataState kind="loading" title="Loading agents" description="Reading the authorized tenant registry." />
      ) : (
        <DataTable
          caption="Registered agents"
          columns={[
            { key: "name", label: "Name" },
            { key: "owner", label: "Owner" },
            { key: "state", label: "State" },
          ]}
          rows={agents.map((agent) => ({
            name: agent.name,
            owner: agent.owner,
            state: agent.state,
          }))}
          emptyDescription="No agents are registered in the selected tenant."
        />
      )}
    </AppShell>
  );
}
