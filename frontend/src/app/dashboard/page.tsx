"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Award,
  Briefcase,
  CheckCircle2,
  Cpu,
  FileSearch,
  Map,
  Sparkles,
  Target,
  Upload,
  ArrowRight,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { AppShell } from "@/components/shared/AppShell";
import { StatCard } from "@/components/shared/StatCard";
import { ChartCard } from "@/components/shared/ChartCard";
import { SkillBadge } from "@/components/shared/SkillBadge";
import { ProgressBar } from "@/components/shared/ProgressBar";
import { DashboardSkeleton } from "@/components/shared/LoadingSkeleton";
import { EmptyState } from "@/components/shared/EmptyState";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import type { DashboardOverview } from "@/types/api";

export default function DashboardPage() {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadDashboard = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getDashboard();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load dashboard.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    api
      .getDashboard()
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load dashboard.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <AppShell title="Student Dashboard">
      {loading && <DashboardSkeleton />}

      {!loading && error && (
        <EmptyState
          icon={Cpu}
          title="Unable to load dashboard"
          description={error}
          action={<Button onClick={() => void loadDashboard()}>Retry</Button>}
        />
      )}

      {!loading && !error && data && (
        <div className="space-y-6">
          {/* Onboarding Banner for New Users (no fabricated stats) */}
          {data.is_new_user && (
            <Card className="p-6 border-indigo-500/30 bg-gradient-to-r from-indigo-500/10 via-violet-500/10 to-cyan-500/10">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div className="space-y-1.5">
                  <div className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-indigo-500">
                    <Sparkles className="h-3.5 w-3.5" />
                    Welcome to SkillBridge
                  </div>
                  <h2 className="text-xl font-bold tracking-tight">
                    Start by analyzing your resume or adding your current skills
                  </h2>
                  <p className="text-sm text-muted-foreground max-w-2xl">
                    Your metrics start at zero until we extract real skills from your PDF/DOCX resume.
                    Upload one now to unlock role match percentages, skill gap charts, and a personalized roadmap.
                  </p>
                </div>
                <div className="flex flex-wrap gap-2.5 shrink-0">
                  <Link href="/resume">
                    <Button variant="gradient">
                      <Upload className="h-4 w-4" />
                      Upload Resume
                    </Button>
                  </Link>
                  <Link href="/profile">
                    <Button variant="outline">Add Skills Manually</Button>
                  </Link>
                </div>
              </div>
            </Card>
          )}

          {/* Top KPI Row */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              title="Total Extracted Skills"
              value={data.stats.total_skills}
              subtitle={`${data.stats.technical_skills} technical · ${data.stats.soft_skills} soft`}
              icon={Award}
              accent="indigo"
            />
            <StatCard
              title="Avg Job Match Score"
              value={`${data.stats.average_job_match}%`}
              subtitle={`Across ${data.recommended_roles.length} top roles`}
              icon={Briefcase}
              accent="cyan"
            />
            <StatCard
              title="Learning Progress"
              value={`${data.stats.learning_progress}%`}
              subtitle={`${data.stats.completed_tasks}/${data.stats.total_tasks} roadmap tasks`}
              icon={Map}
              accent="violet"
            />
            <StatCard
              title="Resumes & Interviews"
              value={`${data.stats.resumes_analyzed} / ${data.stats.interviews_completed}`}
              subtitle="Resumes analyzed / Mock sessions"
              icon={FileSearch}
              accent="emerald"
            />
          </div>

          {/* Main Charts & Recommendations */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            <ChartCard
              title="Recommended Role Matches"
              description="Weighted readiness across target engineering roles"
              action={
                <Link href="/jobs">
                  <Button variant="ghost" size="sm">
                    Explore all <ArrowRight className="h-3.5 w-3.5" />
                  </Button>
                </Link>
              }
              className="lg:col-span-2"
            >
              {data.recommended_roles.length === 0 ? (
                <p className="text-sm text-muted-foreground py-8 text-center">
                  No roles available yet.
                </p>
              ) : (
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={data.recommended_roles.map((r) => ({
                        name: r.title.length > 22 ? `${r.title.slice(0, 20)}...` : r.title,
                        score: r.match_score,
                      }))}
                      margin={{ top: 8, right: 12, left: -12, bottom: 8 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                      <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                      <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="score" name="Match %" fill="#6366F1" radius={[8, 8, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </ChartCard>

            <Card className="flex flex-col justify-between">
              <CardHeader>
                <CardTitle>Skill & Resume Summary</CardTitle>
                <CardDescription>
                  NLP engine mode:{" "}
                  <span className="font-mono text-xs text-indigo-500">
                    {data.ai_capabilities.active_mode}
                  </span>
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {data.latest_resume ? (
                  <div className="rounded-xl border border-border bg-muted/30 p-3.5 space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold text-foreground truncate">
                        {data.latest_resume.filename}
                      </span>
                      <span className="text-[11px] text-muted-foreground">
                        {formatDate(data.latest_resume.created_at)}
                      </span>
                    </div>
                    <p className="text-xs text-muted-foreground line-clamp-3">
                      {data.latest_resume.summary}
                    </p>
                  </div>
                ) : (
                  <p className="text-xs text-muted-foreground">
                    No resume uploaded yet. Upload your PDF or DOCX in Resume Analyzer.
                  </p>
                )}

                <div className="space-y-2">
                  <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                    Top Missing Skills Across Roles
                  </p>
                  {data.top_missing_skills.length > 0 ? (
                    <div className="flex flex-wrap gap-1.5">
                      {data.top_missing_skills.slice(0, 6).map((item) => (
                        <SkillBadge
                          key={item.skill}
                          label={`${item.skill} (${item.demand_count})`}
                          variant="missing"
                        />
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-muted-foreground">No missing skills identified yet.</p>
                  )}
                </div>

                <ProgressBar
                  value={data.stats.learning_progress}
                  label="Career Roadmap Completion"
                  tone="cyan"
                />
              </CardContent>
            </Card>
          </div>

          {/* Bottom Row: Role Readiness List & Recent Activity */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle>Career Readiness Overview</CardTitle>
                  <CardDescription>Click any role to inspect full skill gaps</CardDescription>
                </div>
                <Target className="h-4 w-4 text-indigo-500" />
              </CardHeader>
              <CardContent className="space-y-3">
                {data.recommended_roles.map((role) => (
                  <Link
                    key={role.job_id}
                    href={`/skill-gap?jobId=${role.job_id}`}
                    className="block rounded-xl border border-border p-3.5 hover:border-indigo-500/40 transition-colors"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium">{role.title}</span>
                      <span className="text-xs text-muted-foreground">
                        {role.matched_count} matched · {role.missing_count} missing
                      </span>
                    </div>
                    <ProgressBar
                      value={role.match_score}
                      showValue
                      tone={role.match_score >= 70 ? "emerald" : "indigo"}
                    />
                  </Link>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Recent Activity</CardTitle>
                <CardDescription>Your latest uploads, interviews, and tasks</CardDescription>
              </CardHeader>
              <CardContent>
                {data.recent_activity.length === 0 ? (
                  <p className="text-sm text-muted-foreground py-6 text-center">
                    No activity recorded yet. Upload a resume or start a mock interview!
                  </p>
                ) : (
                  <div className="space-y-3">
                    {data.recent_activity.map((act, idx) => (
                      <div
                        key={`${act.title}-${idx}`}
                        className="flex items-start justify-between gap-3 rounded-xl border border-border/70 p-3"
                      >
                        <div className="flex items-start gap-2.5">
                          <CheckCircle2 className="h-4 w-4 text-indigo-500 mt-0.5 shrink-0" />
                          <div>
                            <p className="text-sm font-medium text-foreground">{act.title}</p>
                            <p className="text-xs text-muted-foreground">{act.meta}</p>
                          </div>
                        </div>
                        <span className="text-[11px] text-muted-foreground shrink-0">
                          {formatDate(act.timestamp)}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </AppShell>
  );
}
