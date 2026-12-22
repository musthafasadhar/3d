export const WhatsAppIcon = () => (
  <svg className="wa" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.300-1.200l-.3-.2-3 .8.8-2.900-.2-.3A8.200 8.200 0 1 1 12 20.200Zm4.500-6.100c-.2-.1-1.500-.7-1.700-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.700 6.700 0 0 1-3.300-2.900c-.2-.4.2-.4.700-1.300.1-.2 0-.3 0-.4l-.8-1.800c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.8.8-1.200 1.900-.8 3.100.6 1.700 2.600 4.300 5.400 5.400 2 .8 2.800.8 3.700.6.6-.1 1.500-.6 1.700-1.200.2-.6.2-1.100.1-1.200l-.3-.2Z" /></svg>
);

/** Rows of dots that grow until they join: the edge of every coloured block. */
export function HalftoneEdge({ id: name, flip = false }: { id: string; flip?: boolean }) {
  const rows = [1.2, 2.1, 3.1, 4.2, 5.4, 6.7, 8];
  const gap = 11;
  const id = `dots-${name}-${flip ? "b" : "t"}`;
  return (
    <svg className={`halftone ${flip ? "flip" : ""}`} width="100%" height={rows.length * gap} aria-hidden="true">
      <defs>
        {rows.map((r, i) => (
          <pattern key={i} id={`${id}${i}`} width={gap} height={gap} patternUnits="userSpaceOnUse" y={i * gap} x={i % 2 ? gap / 2 : 0}>
            <circle cx={gap / 2} cy={gap / 2} r={r} fill="currentColor" />
          </pattern>
        ))}
      </defs>
      {rows.map((_, i) => <rect key={i} x="0" y={i * gap} width="100%" height={gap} fill={`url(#${id}${i})`} />)}
    </svg>
  );
}
