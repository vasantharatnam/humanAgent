import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusBadge } from "@/components/status-badge";
import { ElapsedTime } from "@/components/elapsed-time";
import type { HelpRequest } from "@/lib/types";

export function RequestCard({ request }: { request: HelpRequest }) {
  const context = request.conversation_context
    ? (() => {
        try {
          const parsed = JSON.parse(request.conversation_context);
          return parsed.summary || null;
        } catch {
          return null;
        }
      })()
    : null;

  return (
    <Link href={`/requests/${request.id}`}>
      <Card className="hover:shadow-md transition-shadow cursor-pointer">
        <CardHeader className="pb-2">
          <div className="flex items-start justify-between">
            <CardTitle className="text-base font-medium leading-snug">
              {request.caller_query}
            </CardTitle>
            <StatusBadge status={request.status} />
          </div>
        </CardHeader>
        <CardContent>
          {context && (
            <p className="text-sm text-muted-foreground mb-2 line-clamp-2">
              {context}
            </p>
          )}
          <div className="flex items-center justify-between text-sm text-muted-foreground">
            <span>
              {request.caller_phone || "Unknown caller"}
            </span>
            {request.status === "pending" ? (
              <ElapsedTime since={request.created_at} />
            ) : (
              <span>{new Date(request.created_at).toLocaleDateString()}</span>
            )}
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}
