type PageHeaderProps = {
  title: string;
  description?: string;
};

export function PageHeader({ title, description }: PageHeaderProps) {
  return (
    <header className="mb-8">
      <h1 className="text-3xl font-semibold tracking-tight text-ink">{title}</h1>
      {description ? (
        <p className="mt-2 max-w-3xl text-sm leading-6 text-ink-muted">
          {description}
        </p>
      ) : null}
    </header>
  );
}
