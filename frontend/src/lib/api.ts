const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchJSON<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

// --- Help Requests ---

import type { HelpRequest, HelpRequestStats, KnowledgeEntry } from "./types";

export async function getHelpRequests(status?: string): Promise<HelpRequest[]> {
  const params = status ? `?status=${status}` : "";
  return fetchJSON(`/api/help-requests${params}`);
}

export async function getHelpRequest(id: string): Promise<HelpRequest> {
  return fetchJSON(`/api/help-requests/${id}`);
}

export async function getHelpRequestStats(): Promise<HelpRequestStats> {
  return fetchJSON("/api/help-requests/stats");
}

export async function respondToRequest(
  id: string,
  response: string,
  addToKnowledgeBase: boolean = true
): Promise<HelpRequest> {
  return fetchJSON(`/api/help-requests/${id}/respond`, {
    method: "POST",
    body: JSON.stringify({
      response,
      add_to_knowledge_base: addToKnowledgeBase,
    }),
  });
}

export async function dismissRequest(id: string): Promise<HelpRequest> {
  return fetchJSON(`/api/help-requests/${id}/dismiss`, { method: "POST" });
}

// --- Knowledge Base ---

export async function getKnowledgeEntries(
  source?: string
): Promise<KnowledgeEntry[]> {
  const params = source ? `?source=${source}` : "";
  return fetchJSON(`/api/knowledge${params}`);
}

export async function createKnowledgeEntry(
  question: string,
  answer: string
): Promise<KnowledgeEntry> {
  return fetchJSON("/api/knowledge", {
    method: "POST",
    body: JSON.stringify({ question, answer, source: "manual" }),
  });
}

export async function updateKnowledgeEntry(
  id: string,
  data: { question?: string; answer?: string }
): Promise<KnowledgeEntry> {
  return fetchJSON(`/api/knowledge/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export async function deleteKnowledgeEntry(id: string): Promise<void> {
  await fetchJSON(`/api/knowledge/${id}`, { method: "DELETE" });
}
