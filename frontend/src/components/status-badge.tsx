import { Badge } from "@/components/ui/badge";

const STATUS_CONFIG = {
  pending: { label: "Pending", variant: "outline" as const, className: "border-yellow-500 text-yellow-600 bg-yellow-50" },
  resolved: { label: "Resolved", variant: "outline" as const, className: "border-green-500 text-green-600 bg-green-50" },
  unresolved: { label: "Unresolved", variant: "outline" as const, className: "border-red-500 text-red-600 bg-red-50" },
};

export function StatusBadge({ status }: { status: string }) {
  const config = STATUS_CONFIG[status as keyof typeof STATUS_CONFIG] || STATUS_CONFIG.pending;
  return (
    <Badge variant={config.variant} className={config.className}>
      {config.label}
    </Badge>
  );
}

const SOURCE_CONFIG = {
  seed: { label: "Seeded", className: "border-blue-500 text-blue-600 bg-blue-50" },
  supervisor_learned: { label: "Learned", className: "border-purple-500 text-purple-600 bg-purple-50" },
  manual: { label: "Manual", className: "border-gray-500 text-gray-600 bg-gray-50" },
};

export function SourceBadge({ source }: { source: string }) {
  const config = SOURCE_CONFIG[source as keyof typeof SOURCE_CONFIG] || SOURCE_CONFIG.manual;
  return (
    <Badge variant="outline" className={config.className}>
      {config.label}
    </Badge>
  );
}
