export interface HelpRequest {
  id: string;
  status: "pending" | "resolved" | "unresolved";
  caller_phone: string | null;
  room_name: string | null;
  caller_query: string;
  conversation_context: string | null;
  supervisor_response: string | null;
  created_at: string;
  resolved_at: string | null;
  timeout_seconds: number;
  auto_learned: boolean;
}

export interface HelpRequestStats {
  pending: number;
  resolved: number;
  unresolved: number;
  total: number;
}

export interface KnowledgeEntry {
  id: string;
  question: string;
  answer: string;
  source: "seed" | "supervisor_learned" | "manual";
  source_request_id: string | null;
  created_at: string;
  updated_at: string;
  usage_count: number;
}

export interface WSEvent {
  type: "new_request" | "request_resolved" | "request_expired" | "kb_updated";
  data: Record<string, unknown>;
}
