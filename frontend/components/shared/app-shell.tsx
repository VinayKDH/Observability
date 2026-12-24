import type { ReactNode } from "react";
import Link from "next/link";

type AppShellProps = {
  children: ReactNode;
};

const navigation = [
  { label: "Overview", href: "/" },
  { label: "Agents", href: "/agents" },
  { label: "Executions", href: "/executions" },
  { label: "Traces", href: "/traces" },
  { label: "Analytics", href: "/analytics" },
  { label: "Costs", href: "/costs" },
  { label: "Insights", href: "/recommendations" },
  { label: "Recommendations", href: "/recommendations" },
] as const;

export function AppShell({ children }: AppShellProps) {
  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[240px_minmax(0,1fr)]">
      <aside className="border-b border-line bg-surface lg:min-h-screen lg:border-r lg:border-b-0">
        <div className="flex h-16 items-center gap-3 px-5">
          <div aria-hidden="true" className="grid h-9 w-9 place-items-center rounded-lg bg-accent text-sm font-bold text-white">
            A
          </div>
          <div>
            <p className="text-sm font-semibold text-ink">AgentOps</p>
            <p className="text-xs text-ink-muted">Intelligence</p>
          </div>
        </div>
        <nav aria-label="Primary navigation" className="px-3 pb-4">
          <ul className="grid grid-cols-2 gap-1 sm:grid-cols-3 lg:grid-cols-1">
            {navigation.map((item) => (
              <li key={item.label}>
                <Link
                  href={item.href}
                  className="flex min-h-11 items-center rounded-md px-3 text-sm text-ink-muted hover:bg-blue-50 hover:text-accent"
                >
                  {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </aside>
      <div className="min-w-0">
        <header className="flex h-16 items-center justify-between border-b border-line bg-surface px-5 sm:px-8">
          <p className="text-sm font-semibold text-ink">AgentOps Intelligence</p>
          <p className="text-xs text-ink-muted">Local UI foundation</p>
        </header>
        <main id="main" className="mx-auto max-w-6xl px-5 py-8 sm:px-8 sm:py-10">
          {children}
        </main>
      </div>
    </div>
  );
}
