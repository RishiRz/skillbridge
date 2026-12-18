"use client";

import React, { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Loader2, Map, Plus, Trash2 } from "lucide-react";
import { AppShell } from "@/components/shared/AppShell";
import { RoadmapTimeline } from "@/components/shared/RoadmapTimeline";
import { ProgressBar } from "@/components/shared/ProgressBar";
import { EmptyState } from "@/components/shared/EmptyState";
import { DashboardSkeleton } from "@/components/shared/LoadingSkeleton";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { useToast } from "@/context/ToastContext";
import { api, ApiError } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import type { JobRole, Roadmap } from "@/types/api";

function RoadmapContent() {
  const searchParams = useSearchParams();
  const initialJobId = searchParams.get("jobId") || "";
  const { toast } = useToast();

  const [jobs, setJobs] = useState<JobRole[]>([]);
  const [roadmaps, setRoadmaps] = useState<Roadmap[]>([]);
  const [selectedId, setSelectedId] = useState<string>("");
  const [targetJobId, setTargetJobId] = useState(initialJobId);
  const [weeklyHours, setWeeklyHours] = useState("10");
  const [durationWeeks, setDurationWeeks] = useState("6");
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    let active = true;
    Promise.all([api.listJobs(), api.listRoadmaps()])
      .then(([jobList, mapList]) => {
        if (!active) return;
        setJobs(jobList);
        setRoadmaps(mapList);
        if (!initialJobId && jobList.length > 0) {
          setTargetJobId(jobList[0].id);
        }
        if (mapList.length > 0) {
          setSelectedId(mapList[0].id);
        }
      })
      .catch((err) => {
        if (active) toast(err instanceof ApiError ? err.message : "Failed to load roadmaps.", "error");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [initialJobId, toast]);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetJobId) return;
    setGenerating(true);
    try {
      const created = await api.generateRoadmap({
        target_job_id: targetJobId,
        weekly_hours: Number(weeklyHours) || 10,
        duration_weeks: Number(durationWeeks) || 6,
      });
      setRoadmaps((prev) => [created, ...prev]);
      setSelectedId(created.id);
      toast(`Generated ${created.total_tasks} learning tasks for ${created.target_job_title}.`, "success");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Roadmap generation failed.", "error");
    } finally {
      setGenerating(false);
    }
  };

  const handleToggleTask = async (taskId: string, completed: boolean) => {
    try {
      const updatedTask = await api.toggleTask(taskId, completed);
      setRoadmaps((prev) =>
        prev.map((rm) => {
          if (rm.id !== updatedTask.roadmap_id) return rm;
          const nextTasks = rm.tasks.map((t) => (t.id === taskId ? updatedTask : t));
          const done = nextTasks.filter((t) => t.completed).length;
          return {
            ...rm,
            tasks: nextTasks,
            completed_tasks: done,
            progress_percent: rm.total_tasks > 0 ? Math.round((done / rm.total_tasks) * 1000) / 10 : 0,
          };
        })
      );
      toast(completed ? "Task completed!" : "Task marked incomplete.", "success");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Failed to update task.", "error");
    }
  };

  const handleDeleteRoadmap = async (id: string) => {
    try {
      await api.deleteRoadmap(id);
      const next = roadmaps.filter((r) => r.id !== id);
      setRoadmaps(next);
      if (selectedId === id) setSelectedId(next[0]?.id || "");
      toast("Roadmap deleted.", "info");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Failed to delete roadmap.", "error");
    }
  };

  const activeRoadmap = roadmaps.find((r) => r.id === selectedId) || roadmaps[0] || null;

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Generate Personalized Career Roadmap</CardTitle>
          <CardDescription>
            Builds phased weekly learning milestones directly from your prioritized skill gaps.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleGenerate} className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-end">
            <div className="space-y-1.5 sm:col-span-2">
              <label htmlFor="rm-job" className="text-xs font-medium text-muted-foreground">Target Role</label>
              <Select id="rm-job" value={targetJobId} onChange={(e) => setTargetJobId(e.target.value)}>
                {jobs.map((j) => (
                  <option key={j.id} value={j.id}>{j.title}</option>
                ))}
              </Select>
            </div>
            <div className="space-y-1.5">
              <label htmlFor="rm-hrs" className="text-xs font-medium text-muted-foreground">Hours / Week</label>
              <Input
                id="rm-hrs"
                type="number"
                min={2}
                max={50}
                value={weeklyHours}
                onChange={(e) => setWeeklyHours(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label htmlFor="rm-wks" className="text-xs font-medium text-muted-foreground">Duration (Weeks)</label>
              <div className="flex gap-2">
                <Input
                  id="rm-wks"
                  type="number"
                  min={2}
                  max={16}
                  value={durationWeeks}
                  onChange={(e) => setDurationWeeks(e.target.value)}
                />
                <Button type="submit" variant="gradient" disabled={generating} className="shrink-0">
                  {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Plus className="h-4 w-4" />}
                  Generate
                </Button>
              </div>
            </div>
          </form>
        </CardContent>
      </Card>

      {loading ? (
        <DashboardSkeleton />
      ) : roadmaps.length === 0 ? (
        <EmptyState
          icon={Map}
          title="No career roadmaps yet"
          description="Select a target role above and click Generate to create your phased weekly learning plan."
        />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card className="h-fit">
            <CardHeader>
              <CardTitle>Saved Roadmaps ({roadmaps.length})</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2.5">
              {roadmaps.map((rm) => (
                <div
                  key={rm.id}
                  onClick={() => setSelectedId(rm.id)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => e.key === "Enter" && setSelectedId(rm.id)}
                  className={`rounded-xl border p-3.5 cursor-pointer transition-colors ${
                    activeRoadmap?.id === rm.id
                      ? "border-indigo-500 bg-indigo-500/10"
                      : "border-border hover:bg-muted/50"
                  }`}
                >
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <div>
                      <p className="text-sm font-semibold">{rm.target_job_title}</p>
                      <p className="text-xs text-muted-foreground">
                        {rm.duration_weeks}w · {rm.weekly_hours}h/wk · {formatDate(rm.created_at)}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        void handleDeleteRoadmap(rm.id);
                      }}
                      aria-label="Delete roadmap"
                      className="rounded-lg p-1 text-muted-foreground hover:text-rose-500 cursor-pointer"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                  <ProgressBar value={rm.progress_percent} tone="emerald" />
                </div>
              ))}
            </CardContent>
          </Card>

          {activeRoadmap && (
            <div className="lg:col-span-2 space-y-5">
              <Card className="p-5">
                <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
                  <div>
                    <h2 className="text-lg font-bold">{activeRoadmap.target_job_title}</h2>
                    <p className="text-xs text-muted-foreground">
                      {activeRoadmap.completed_tasks} of {activeRoadmap.total_tasks} milestones completed
                    </p>
                  </div>
                  <span className="text-xl font-bold text-indigo-500">
                    {activeRoadmap.progress_percent}%
                  </span>
                </div>
                <ProgressBar value={activeRoadmap.progress_percent} showValue={false} tone="indigo" />
              </Card>

              <RoadmapTimeline
                tasks={activeRoadmap.tasks}
                onToggleTask={handleToggleTask}
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function RoadmapPage() {
  return (
    <AppShell title="Career Roadmap">
      <Suspense fallback={<DashboardSkeleton />}>
        <RoadmapContent />
      </Suspense>
    </AppShell>
  );
}
