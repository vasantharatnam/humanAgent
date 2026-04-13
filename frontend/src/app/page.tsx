"use client";

import { useCallback } from "react";
import { RequestCard } from "@/components/request-card";
import { StatsHeader } from "@/components/stats-header";
import { useRequests } from "@/hooks/useRequests";
import { useWebSocket } from "@/hooks/useWebSocket";
import type { WSEvent } from "@/lib/types";

export default function DashboardPage() {
  const { requests, stats, loading, refresh } = useRequests("pending");

  const handleWSEvent = useCallback(
    (event: WSEvent) => {
      if (
        event.type === "new_request" ||
        event.type === "request_resolved" ||
        event.type === "request_expired"
      ) {
        refresh();
      }
    },
    [refresh]
  );

  useWebSocket(handleWSEvent);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Dashboard</h2>
        <p className="text-muted-foreground">
          Live pending requests from callers
        </p>
      </div>

      <StatsHeader stats={stats} />

      {loading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : requests.length === 0 ? (
        <div className="text-center py-12 text-muted-foreground">
          <p className="text-lg">No pending requests</p>
          <p className="text-sm">
            New requests from callers will appear here in real-time
          </p>
        </div>
      ) : (
        <div className="grid gap-4">
          {requests.map((req) => (
            <RequestCard key={req.id} request={req} />
          ))}
        </div>
      )}
    </div>
  );
}
