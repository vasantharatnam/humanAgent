"use client";

import { useState } from "react";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { StatusBadge } from "@/components/status-badge";
import { useRequests } from "@/hooks/useRequests";
import Link from "next/link";

export default function HistoryPage() {
  const [filter, setFilter] = useState<string | undefined>(undefined);
  const { requests, loading } = useRequests(filter);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">History</h2>
        <p className="text-muted-foreground">All past help requests</p>
      </div>

      <Tabs
        defaultValue="all"
        onValueChange={(v) => setFilter(v === "all" ? undefined : v)}
      >
        <TabsList>
          <TabsTrigger value="all">All</TabsTrigger>
          <TabsTrigger value="resolved">Resolved</TabsTrigger>
          <TabsTrigger value="unresolved">Unresolved</TabsTrigger>
          <TabsTrigger value="pending">Pending</TabsTrigger>
        </TabsList>
      </Tabs>

      {loading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : requests.length === 0 ? (
        <p className="text-muted-foreground text-center py-8">
          No requests found.
        </p>
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Question</TableHead>
              <TableHead className="w-28">Status</TableHead>
              <TableHead className="w-40">Response</TableHead>
              <TableHead className="w-36">Date</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {requests.map((req) => (
              <TableRow key={req.id}>
                <TableCell>
                  <Link
                    href={`/requests/${req.id}`}
                    className="hover:underline font-medium"
                  >
                    {req.caller_query}
                  </Link>
                </TableCell>
                <TableCell>
                  <StatusBadge status={req.status} />
                </TableCell>
                <TableCell className="text-sm text-muted-foreground truncate max-w-[200px]">
                  {req.supervisor_response || "-"}
                </TableCell>
                <TableCell className="text-sm text-muted-foreground">
                  {new Date(req.created_at).toLocaleDateString()}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  );
}
