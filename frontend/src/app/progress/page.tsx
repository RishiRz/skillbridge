"use client";

import React, { useEffect, useState } from "react";
import { Award, CheckCircle2, FileText, TrendingUp } from "lucide-react";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { AppShell } from "@/components/shared/AppShell";
import { StatCard } from "@/components/shared/StatCard";
import { ChartCard } from "@/components/shared/ChartCard";
import { EmptyState } from "@/components/shared/EmptyState";
import { DashboardSkeleton } from "@/components/shared/LoadingSkeleton";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useToast } from "@/context/ToastContext";
import { api, ApiError } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import type { ProgressAnalytics } from "@/types/api";

export default function ProgressPage() {
  const { toast } = useToast();
  const [data, setData] = useState<ProgressAnalytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    api
      .getProgress()
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) toast(err instanceof ApiError ? err.message : "Failed to load analytics.", "error");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [toast]);

  return (
    <AppShell title="Progress Analytics">
      {loading ? (
        <DashboardSkeleton />
      ) : !data ? (
        <EmptyState
          icon={TrendingUp}
          title="No progress metrics available"
          description="Upload resumes, complete roadmap milestones, and practice mock interviews to see your progress analytics."
        />
      ) : (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <StatCard
              title="Tracked Skills"
              value={data.total_skills}
              subtitle="Across technical & soft domains"
              icon={Award}
              accent="indigo"
            />
            <StatCard
              title="Completed Milestones"
              value={`${data.completed_tasks_count} / ${data.total_tasks}`}
              subtitle="Roadmap learning tasks"
              icon={CheckCircle2}
              accent="emerald"
            />
            <StatCard
              title="Resume Iterations"
              value={data.resume_history.length}
              subtitle="Analyzed & stored documents"
              icon={FileText}
              accent="cyan"
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ChartCard
              title="Skill Depth by Category"
              description="Average self/parsed proficiency (1–5) & skill count"
            >
              {data.category_progress.length === 0 ? (
                <p className="text-sm text-muted-foreground py-12 text-center">
                  No skills tracked yet.
                </p>
              ) : (
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.category_progress}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                      <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="skills_count" name="Skills" fill="#6366F1" radius={[8, 8, 0, 0]} />
                      <Bar dataKey="avg_proficiency" name="Avg Level (1-5)" fill="#06B6D4" radius={[8, 8, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </ChartCard>

            <ChartCard
              title="Mock Interview Score Trend"
              description="Rubric evaluation progression across practice sessions"
            >
              {data.interview_trend.length === 0 ? (
                <p className="text-sm text-muted-foreground py-12 text-center">
                  Complete mock interviews to visualize your score trend.
                </p>
              ) : (
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart
                      data={data.interview_trend.map((iv, idx) => ({
                        session: `#${idx + 1} ${iv.role.split(" ")[0]}`,
                        score: iv.score,
                      }))}
                    >
                      <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                      <XAxis dataKey="session" tick={{ fontSize: 11 }} />
                      <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Line
                        type="monotone"
                        dataKey="score"
                        name="Rubric Score %"
                        stroke="#8B5CF6"
                        strokeWidth={3}
                        dot={{ r: 4 }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              )}
            </ChartCard>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Resume Analysis History</CardTitle>
                <CardDescription>Document growth and skill extraction coverage</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2.5">
                {data.resume_history.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No resumes analyzed yet.</p>
                ) : (
                  data.resume_history.map((r) => (
                    <div
                      key={r.id}
                      className="flex items-center justify-between rounded-xl border border-border p-3 text-sm"
                    >
                      <div>
                        <p className="font-medium">{r.filename}</p>
                        <p className="text-xs text-muted-foreground">
                          {r.word_count} words · {r.skill_count} skills extracted
                        </p>
                      </div>
                      <span className="text-xs text-muted-foreground">{formatDate(r.created_at)}</span>
                    </div>
                  ))
                )}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Completed Learning Milestones</CardTitle>
                <CardDescription>Verified achievements from your career roadmaps</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2.5">
                {data.completed_tasks.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No tasks completed yet.</p>
                ) : (
                  data.completed_tasks.map((t) => (
                    <div
                      key={t.id}
                      className="flex items-center justify-between rounded-xl border border-border p-3 text-sm"
                    >
                      <div>
                        <p className="font-medium">{t.title}</p>
                        <p className="text-xs text-muted-foreground">
                          {t.skill} · {t.phase}
                        </p>
                      </div>
                      <span className="text-xs text-muted-foreground">{formatDate(t.completed_at)}</span>
                    </div>
                  ))
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </AppShell>
  );
}
