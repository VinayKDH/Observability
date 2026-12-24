"use client";

import { useId, useState, type ReactNode } from "react";

type DisclosureProps = {
  label: string;
  children: ReactNode;
  defaultOpen?: boolean;
};

export function Disclosure({ label, children, defaultOpen = false }: DisclosureProps) {
  const [open, setOpen] = useState(defaultOpen);
  const contentId = useId();

  return (
    <div className="rounded-lg border border-line bg-surface">
      <button
        type="button"
        aria-expanded={open}
        aria-controls={contentId}
        onClick={() => setOpen((current) => !current)}
        className="flex min-h-11 w-full items-center justify-between gap-4 rounded-lg px-4 py-3 text-left text-sm font-semibold text-ink hover:bg-surface-subtle focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
      >
        {label}
        <span aria-hidden="true" className="text-lg font-normal text-ink-muted">
          {open ? "−" : "+"}
        </span>
      </button>
      <div id={contentId} hidden={!open} className="border-t border-line px-4 py-4 text-sm leading-6 text-ink-muted">
        {children}
      </div>
    </div>
  );
}
