import type { VenomStatus } from "@/lib/data";

export function VenomBadge({ status, label, size = "sm" }: { status: VenomStatus | string; label: string; size?: "sm" | "lg" }) {
  return <span className={`venom venom-${status} venom-${size}`}>{label}</span>;
}
