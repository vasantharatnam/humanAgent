"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusBadge } from "@/components/status-badge";
import { ElapsedTime } from "@/components/elapsed-time";
import { ResponseForm } from "@/components/response-form";
import { getHelpRequest } from "@/lib/api";
import type { HelpRequest } from "@/lib/types";

export default function RequestDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [request, setRequest] = useState<HelpRequest | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const data = await getHelpRequest(params.id as string);
        setRequest(data);
      } catch (err) {
        console.error("Failed to load request:", err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [params.id]);

  if (loading) return <p className="text-muted-foreground">Loading...</p>;
  if (!request) return <p className="text-red-500">Request not found.</p>;

  const context = request.conversation_context
    ? (() => {
        try {
          return JSON.parse(request.conversation_context);
        } catch {
          return null;
        }
      })()
    : null;

  return (
    <div className="max-w-2xl space-y-6">
      <button
        onClick={() => router.back()}
        className="text-sm text-muted-foreground hover:text-foreground"
      >
        &larr; Back
      </button>

      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-2xl font-bold">Help Request</h2>
          <p className="text-xs text-muted-foreground font-mono">
            {request.id}
          </p>
        </div>
        <StatusBadge status={request.status} />
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Caller Question</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-lg">{request.caller_query}</p>
          <div className="flex gap-4 mt-3 text-sm text-muted-foreground">
            <span>{request.caller_phone || "Unknown caller"}</span>
            {request.status === "pending" && (
              <span>
                Waiting: <ElapsedTime since={request.created_at} />
              </span>
            )}
            {request.resolved_at && (
              <span>
                Resolved: {new Date(request.resolved_at).toLocaleString()}
              </span>
            )}
          </div>
        </CardContent>
      </Card>

      {context && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Conversation Context</CardTitle>
          </CardHeader>
          <CardContent>
            {context.summary ? (
              <p className="text-sm">{context.summary}</p>
            ) : (
              <pre className="text-sm whitespace-pre-wrap">
                {JSON.stringify(context, null, 2)}
              </pre>
            )}
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Response</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponseForm
            request={request}
            onResolved={(updated) => setRequest(updated)}
          />
        </CardContent>
      </Card>
    </div>
  );
}
