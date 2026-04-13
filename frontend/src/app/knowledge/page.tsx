"use client";

import { useState, useEffect, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { SourceBadge } from "@/components/status-badge";
import {
  getKnowledgeEntries,
  createKnowledgeEntry,
  updateKnowledgeEntry,
  deleteKnowledgeEntry,
} from "@/lib/api";
import type { KnowledgeEntry } from "@/lib/types";

export default function KnowledgePage() {
  const [entries, setEntries] = useState<KnowledgeEntry[]>([]);
  const [filter, setFilter] = useState<string | undefined>(undefined);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [newQ, setNewQ] = useState("");
  const [newA, setNewA] = useState("");

  // Edit state
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editQ, setEditQ] = useState("");
  const [editA, setEditA] = useState("");

  // Expanded row state
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const data = await getKnowledgeEntries(filter);
      setEntries(data);
    } catch (err) {
      console.error("Failed to fetch KB:", err);
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const handleAdd = async () => {
    if (!newQ.trim() || !newA.trim()) return;
    await createKnowledgeEntry(newQ.trim(), newA.trim());
    setNewQ("");
    setNewA("");
    setShowForm(false);
    refresh();
  };

  const handleEdit = (entry: KnowledgeEntry) => {
    setEditingId(entry.id);
    setEditQ(entry.question);
    setEditA(entry.answer);
    setExpandedId(entry.id);
  };

  const handleSaveEdit = async () => {
    if (!editingId || !editQ.trim() || !editA.trim()) return;
    await updateKnowledgeEntry(editingId, {
      question: editQ.trim(),
      answer: editA.trim(),
    });
    setEditingId(null);
    refresh();
  };

  const handleCancelEdit = () => {
    setEditingId(null);
    setEditQ("");
    setEditA("");
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Delete this knowledge base entry?")) return;
    await deleteKnowledgeEntry(id);
    if (expandedId === id) setExpandedId(null);
    if (editingId === id) setEditingId(null);
    refresh();
  };

  const toggleExpand = (id: string) => {
    if (editingId) return;
    setExpandedId(expandedId === id ? null : id);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold">Knowledge Base</h2>
          <p className="text-muted-foreground">
            Answers the AI agent uses to help callers ({entries.length} entries)
          </p>
        </div>
        <Button onClick={() => setShowForm(!showForm)}>
          {showForm ? "Cancel" : "Add Entry"}
        </Button>
      </div>

      {showForm && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">New Knowledge Entry</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Input
              placeholder="Question (e.g., Do you offer gift cards?)"
              value={newQ}
              onChange={(e) => setNewQ(e.target.value)}
            />
            <Textarea
              placeholder="Answer (e.g., Yes! Gift cards are available in any amount...)"
              value={newA}
              onChange={(e) => setNewA(e.target.value)}
              rows={3}
            />
            <Button onClick={handleAdd} disabled={!newQ.trim() || !newA.trim()}>
              Save Entry
            </Button>
          </CardContent>
        </Card>
      )}

      <Tabs
        defaultValue="all"
        onValueChange={(v) => setFilter(v === "all" ? undefined : v)}
      >
        <TabsList>
          <TabsTrigger value="all">All</TabsTrigger>
          <TabsTrigger value="seed">Seeded</TabsTrigger>
          <TabsTrigger value="supervisor_learned">Learned</TabsTrigger>
          <TabsTrigger value="manual">Manual</TabsTrigger>
        </TabsList>
      </Tabs>

      {loading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : entries.length === 0 ? (
        <p className="text-muted-foreground text-center py-8">
          No knowledge base entries found.
        </p>
      ) : (
        <div className="space-y-2">
          {entries.map((entry) => {
            const isExpanded = expandedId === entry.id;
            const isEditing = editingId === entry.id;

            return (
              <Card
                key={entry.id}
                className={`transition-shadow ${!isEditing ? "cursor-pointer hover:shadow-md" : ""}`}
              >
                <div
                  className="p-4"
                  onClick={() => toggleExpand(entry.id)}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <p className="font-medium">{entry.question}</p>
                      {!isExpanded && (
                        <p className="text-sm text-muted-foreground mt-1 line-clamp-1">
                          {entry.answer}
                        </p>
                      )}
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      <SourceBadge source={entry.source} />
                      <span className="text-xs text-muted-foreground w-12 text-right">
                        {entry.usage_count} uses
                      </span>
                    </div>
                  </div>

                  {isExpanded && !isEditing && (
                    <div className="mt-3 pt-3 border-t space-y-3">
                      <div>
                        <p className="text-xs font-medium text-muted-foreground mb-1">
                          Answer
                        </p>
                        <p className="text-sm whitespace-pre-wrap">
                          {entry.answer}
                        </p>
                      </div>
                      <div className="flex items-center gap-2 text-xs text-muted-foreground">
                        <span>
                          Created: {new Date(entry.created_at).toLocaleDateString()}
                        </span>
                        {entry.source_request_id && (
                          <span>
                            | From request: {entry.source_request_id.slice(0, 8)}...
                          </span>
                        )}
                      </div>
                      <div className="flex gap-2" onClick={(e) => e.stopPropagation()}>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleEdit(entry)}
                        >
                          Edit
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleDelete(entry.id)}
                          className="text-red-500 hover:text-red-700"
                        >
                          Delete
                        </Button>
                      </div>
                    </div>
                  )}

                  {isEditing && (
                    <div
                      className="mt-3 pt-3 border-t space-y-3"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <div>
                        <label className="text-xs font-medium text-muted-foreground">
                          Question
                        </label>
                        <Input
                          value={editQ}
                          onChange={(e) => setEditQ(e.target.value)}
                          className="mt-1"
                        />
                      </div>
                      <div>
                        <label className="text-xs font-medium text-muted-foreground">
                          Answer
                        </label>
                        <Textarea
                          value={editA}
                          onChange={(e) => setEditA(e.target.value)}
                          rows={4}
                          className="mt-1"
                        />
                      </div>
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          onClick={handleSaveEdit}
                          disabled={!editQ.trim() || !editA.trim()}
                        >
                          Save
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={handleCancelEdit}
                        >
                          Cancel
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleDelete(entry.id)}
                          className="ml-auto text-red-500 hover:text-red-700"
                        >
                          Delete
                        </Button>
                      </div>
                    </div>
                  )}
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
