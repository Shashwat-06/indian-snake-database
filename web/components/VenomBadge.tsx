import type { VenomStatus } from "@/lib/data";

// Four danger groups, each with its own colour, icon and plain words, used the same way everywhere.
export type DangerGroup = "danger" | "mild" | "unknown" | "harmless";

export function dangerGroup(status: VenomStatus | string): DangerGroup {
  if (status === "highly_venomous" || status === "venomous") return "danger";
  if (status === "mildly_venomous") return "mild";
  if (status === "likely_non_venomous" || status === "non_venomous") return "harmless";
  return "unknown";
}

export const DANGER_GROUPS: { key: DangerGroup; label: string; hint: string }[] = [
  { key: "danger", label: "Dangerous", hint: "Venomous: a bite can kill. Hospital immediately." },
  { key: "mild", label: "Mildly venomous", hint: "Usually only local pain or swelling. Still see a doctor." },
  { key: "unknown", label: "Unknown", hint: "Not studied yet: treat as venomous." },
  { key: "harmless", label: "Probably harmless", hint: "Not dangerous to people, as far as we know." },
];

export function DangerIcon({ group, size = 16 }: { group: DangerGroup; size?: number }) {
  const common = { width: size, height: size, viewBox: "0 0 24 24", "aria-hidden": true, className: "icon" } as const;
  if (group === "danger")
    return (
      <svg {...common}>
        <path d="M12 2 1 21h22L12 2Z" fill="currentColor" />
        <path d="M12 9v5" stroke="#fff" strokeWidth="2.4" strokeLinecap="round" />
        <circle cx="12" cy="17.3" r="1.4" fill="#fff" />
      </svg>
    );
  if (group === "mild")
    return (
      <svg {...common}>
        <circle cx="12" cy="12" r="10" fill="currentColor" />
        <path d="M12 7v6" stroke="#fff" strokeWidth="2.4" strokeLinecap="round" />
        <circle cx="12" cy="16.8" r="1.4" fill="#fff" />
      </svg>
    );
  if (group === "unknown")
    return (
      <svg {...common}>
        <circle cx="12" cy="12" r="10" fill="currentColor" />
        <path d="M9.3 9.2a2.8 2.8 0 1 1 3.9 2.6c-.8.4-1.2 1-1.2 1.9v.5" stroke="#fff" strokeWidth="2.2" fill="none" strokeLinecap="round" />
        <circle cx="12" cy="17.6" r="1.3" fill="#fff" />
      </svg>
    );
  return (
    <svg {...common}>
      <path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5l-8-3Z" fill="currentColor" />
      <path d="m8.5 12 2.4 2.4 4.6-4.8" stroke="#fff" strokeWidth="2.2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function VenomBadge({ status, label, size = "sm" }: { status: VenomStatus | string; label: string; size?: "sm" | "lg" }) {
  const g = dangerGroup(status);
  return (
    <span className={`venom venom-${status} venom-${size}`}>
      <DangerIcon group={g} size={size === "lg" ? 18 : 13} />
      {label}
    </span>
  );
}
