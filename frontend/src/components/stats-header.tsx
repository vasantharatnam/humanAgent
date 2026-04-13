import { Card, CardContent } from "@/components/ui/card";
import type { HelpRequestStats } from "@/lib/types";

export function StatsHeader({ stats }: { stats: HelpRequestStats }) {
  const items = [
    { label: "Pending", value: stats.pending, color: "text-yellow-600" },
    { label: "Resolved", value: stats.resolved, color: "text-green-600" },
    { label: "Unresolved", value: stats.unresolved, color: "text-red-600" },
    { label: "Total", value: stats.total, color: "text-foreground" },
  ];

  return (
    <div className="grid grid-cols-4 gap-4">
      {items.map((item) => (
        <Card key={item.label}>
          <CardContent className="pt-4 pb-4">
            <p className="text-sm text-muted-foreground">{item.label}</p>
            <p className={`text-2xl font-bold ${item.color}`}>{item.value}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
