"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { respondToRequest, dismissRequest } from "@/lib/api";
import type { HelpRequest } from "@/lib/types";

interface ResponseFormProps {
  request: HelpRequest;
  onResolved: (updated: HelpRequest) => void;
}

export function ResponseForm({ request, onResolved }: ResponseFormProps) {
  const [response, setResponse] = useState("");
  const [addToKB, setAddToKB] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async () => {
    if (!response.trim()) return;
    setSubmitting(true);
    try {
      const updated = await respondToRequest(request.id, response.trim(), addToKB);
      onResolved(updated);
    } catch (err) {
      console.error("Failed to submit response:", err);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDismiss = async () => {
    setSubmitting(true);
    try {
      const updated = await dismissRequest(request.id);
      onResolved(updated);
    } catch (err) {
      console.error("Failed to dismiss:", err);
    } finally {
      setSubmitting(false);
    }
  };

  if (request.status !== "pending") {
    return (
      <div className="rounded-lg border p-4 bg-muted/50">
        <p className="text-sm font-medium mb-1">
          {request.status === "resolved" ? "Supervisor Response" : "Request Dismissed"}
        </p>
        <p className="text-sm">
          {request.supervisor_response || "No response provided."}
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <Textarea
        placeholder="Type your answer for the caller..."
        value={response}
        onChange={(e) => setResponse(e.target.value)}
        rows={4}
      />
      <div className="flex items-center gap-2">
        <input
          type="checkbox"
          id="add-to-kb"
          checked={addToKB}
          onChange={(e) => setAddToKB(e.target.checked)}
          className="rounded"
        />
        <label htmlFor="add-to-kb" className="text-sm text-muted-foreground">
          Add to knowledge base for future callers
        </label>
      </div>
      <div className="flex gap-2">
        <Button onClick={handleSubmit} disabled={submitting || !response.trim()}>
          {submitting ? "Submitting..." : "Send Response"}
        </Button>
        <Button variant="outline" onClick={handleDismiss} disabled={submitting}>
          Dismiss
        </Button>
      </div>
    </div>
  );
}
