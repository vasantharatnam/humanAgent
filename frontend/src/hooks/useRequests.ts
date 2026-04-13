"use client";

import { useState, useEffect, useCallback } from "react";
import type { HelpRequest, HelpRequestStats } from "@/lib/types";
import { getHelpRequests, getHelpRequestStats } from "@/lib/api";

export function useRequests(status?: string) {
  const [requests, setRequests] = useState<HelpRequest[]>([]);
  const [stats, setStats] = useState<HelpRequestStats>({
    pending: 0,
    resolved: 0,
    unresolved: 0,
    total: 0,
  });
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      const [reqs, st] = await Promise.all([
        getHelpRequests(status),
        getHelpRequestStats(),
      ]);
      setRequests(reqs);
      setStats(st);
    } catch (err) {
      console.error("Failed to fetch requests:", err);
    } finally {
      setLoading(false);
    }
  }, [status]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return { requests, stats, loading, refresh, setRequests };
}
