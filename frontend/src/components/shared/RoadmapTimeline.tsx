"use client";

import React, { useState } from "react";
import { CheckCircle2, Circle, ChevronDown, ChevronRight, ExternalLink, Clock } from "lucide-react";
import { Card } from "@/components/ui/card";
import { SkillBadge } from "@/components/shared/SkillBadge";
import { cn } from "@/lib/utils";
import type { LearningTask } from "@/types/api";

interface RoadmapTimelineProps {
  tasks: LearningTask[];
  onToggleTask: (taskId: string, completed: boolean) => Promise<void>;
}

export function RoadmapTimeline({ tasks, onToggleTask }: RoadmapTimelineProps) {
  const [expandedIds, setExpandedIds] = useState<Record<string, boolean>>({});
  const [busyId, setBusyId] = useState<string | null>(null);

  const phases = Array.from(new Set(tasks.map((t) => t.phase)));

  const toggleExpand = (id: string) => {
    setExpandedIds((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const handleCheck = async (task: LearningTask) => {
    setBusyId(task.id);
    try {
      await onToggleTask(task.id, !task.completed);
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="space-y-6">
      {phases.map((phase) => {
        const phaseTasks = tasks.filter((t) => t.phase === phase);
        const doneCount = phaseTasks.filter((t) => t.completed).length;
        return (
          <div key={phase} className="space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-semibold uppercase tracking-wider text-indigo-500">
                {phase}
              </h3>
              <span className="text-xs text-muted-foreground">
                {doneCount}/{phaseTasks.length} completed
              </span>
            </div>

            <div className="space-y-2.5 border-l-2 border-indigo-500/25 pl-4">
              {phaseTasks.map((task) => {
                const expanded = !!expandedIds[task.id];
                return (
                  <Card
                    key={task.id}
                    className={cn(
                      "p-4 transition-all",
                      task.completed && "opacity-80 bg-muted/30"
                    )}
                  >
                    <div className="flex items-start gap-3">
                      <button
                        type="button"
                        disabled={busyId === task.id}
                        onClick={() => void handleCheck(task)}
                        aria-label={
                          task.completed
                            ? `Mark ${task.title} incomplete`
                            : `Mark ${task.title} complete`
                        }
                        className="mt-0.5 text-indigo-500 hover:scale-105 transition-transform cursor-pointer disabled:opacity-50"
                      >
                        {task.completed ? (
                          <CheckCircle2 className="h-5 w-5 text-emerald-500" />
                        ) : (
                          <Circle className="h-5 w-5 text-muted-foreground" />
                        )}
                      </button>

                      <div className="flex-1 min-w-0">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <button
                            type="button"
                            onClick={() => toggleExpand(task.id)}
                            className="flex items-center gap-1.5 text-left font-medium text-sm text-foreground hover:text-indigo-500 transition-colors cursor-pointer"
                          >
                            {expanded ? (
                              <ChevronDown className="h-4 w-4 shrink-0" />
                            ) : (
                              <ChevronRight className="h-4 w-4 shrink-0" />
                            )}
                            <span className={cn(task.completed && "line-through text-muted-foreground")}>
                              {task.title}
                            </span>
                          </button>

                          <div className="flex items-center gap-2">
                            <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
                              <Clock className="h-3.5 w-3.5" />
                              Week {task.week} · {task.estimated_hours}h
                            </span>
                            <SkillBadge
                              label={task.skill}
                              variant={task.completed ? "matched" : "technical"}
                            />
                          </div>
                        </div>

                        {expanded && (
                          <div className="mt-3 space-y-2.5 pt-2.5 border-t border-border text-sm text-muted-foreground">
                            <p>{task.description}</p>
                            <a
                              href={task.resource_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex items-center gap-1.5 text-xs font-medium text-indigo-500 hover:underline"
                            >
                              {task.resource_title}
                              <ExternalLink className="h-3.5 w-3.5" />
                            </a>
                          </div>
                        )}
                      </div>
                    </div>
                  </Card>
                );
              })}
            </div>
          </div>
        );
      })}
    </div>
  );
}
