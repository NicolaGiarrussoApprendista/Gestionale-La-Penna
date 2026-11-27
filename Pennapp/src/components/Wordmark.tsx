export function Wordmark({
  name = 'Pennapp',
  className = '',
}: {
  name?: string;
  className?: string;
}) {
  return (
    <span className={`wordmark ${className}`.trim()}>
      {name}
      <span className="wordmark__dot" aria-hidden="true">
        .
      </span>
    </span>
  );
}
