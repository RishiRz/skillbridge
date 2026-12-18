"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ExternalLink, Map, Target } from "lucide-react";
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { AppShell } from "@/components/shared/AppShell";
import { ChartCard } from "@/components/shared/ChartCard";
import { ProgressBar } from "@/components/shared/ProgressBar";
import { EmptyState } from "@/components/shared/EmptyState";
import { DashboardSkeleton } from "@/components/shared/LoadingSkeleton";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { useToast } from "@/context/ToastContext";
import { api, ApiError } from "@/lib/api";
import type { JobRole, SkillGapAnalysis } from "@/types/api";

function SkillGapContent() {
  const searchParams = useSearchParams();
  const initialJobId = searchParams.get("jobId") || "";
  const { toast } = useToast();

  const [jobs, setJobs] = useState<JobRole[]>([]);
  const [selectedJobId, setSelectedJobId] = useState(initialJobId);
  const [analysis, setAnalysis] = useState<SkillGapAnalysis | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    api
      .listJobs()
      .then((list) => {
        if (!active) return;
        setJobs(list);
        if (!initialJobId && list.length > 0) {
          setSelectedJobId(list[0].id);
        }
      })
      .catch((err) => {
        if (active) {
          toast(err instanceof ApiError ? err.message : "Failed to load roles.", "error");
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [initialJobId, toast]);

  useEffect(() => {
    if (!selectedJobId) return;
    let active = true;
    api
      .getSkillGap(selectedJobId)
      .then((res) => {
        if (active) setAnalysis(res);
      })
      .catch((err) => {
        if (active) toast(err instanceof ApiError ? err.message : "Failed to compute skill gap.", "error");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [selectedJobId, toast]);

  const priorityTone = (p: string) => {
    if (p === "High") return "bg-rose-500/10 text-rose-500 border-rose-500/25";
    if (p === "Medium") return "bg-amber-500/10 text-amber-500 border-amber-500/25";
    return "bg-cyan-500/10 text-cyan-500 border-cyan-500/25";
  };

  return (
    <div className="space-y-6">
      <Card className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <label htmlFor="target-job" className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Target Role Comparison
          </label>
          <Select
            id="target-job"
            value={selectedJobId}
            onChange={(e) => setSelectedJobId(e.target.value)}
            className="sm:w-80"
          >
            {jobs.map((j) => (
              <option key={j.id} value={j.id}>
                {j.title} ({j.category})
              </option>
            ))}
          </Select>
        </div>

        {analysis && (
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-xs text-muted-foreground">Overall Readiness</p>
              <p className="text-2xl font-bold text-indigo-500">{analysis.overall_readiness}%</p>
            </div>
            <Link href={`/roadmap?jobId=${analysis.target_job_id}`}>
              <Button variant="gradient">
                <Map className="h-4 w-4" />
                Generate Roadmap
              </Button>
            </Link>
          </div>
        )}
      </Card>

      {loading ? (
        <DashboardSkeleton />
      ) : !analysis ? (
        <EmptyState
          icon={Target}
          title="Select a role to analyze"
          description="Choose a target role above to view your radar coverage and prioritized skill gaps."
        />
      ) : (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ChartCard
              title="Category Readiness Radar"
              description="Current capability vs 100% target requirement per domain"
            >
              <div className="h-80 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={analysis.category_metrics}>
                    <PolarGrid opacity={0.25} />
                    <PolarAngleAxis dataKey="category" tick={{ fontSize: 11 }} />
                    <PolarRadiusAxis domain={[0, 100]} tick={{ fontSize: 10 }} />
                    <Radar
                      name="Your Readiness %"
                      dataKey="current_score"
                      stroke="#6366F1"
                      fill="#6366F1"
                      fillOpacity={0.35}
                    />
                    <Radar
                      name="Target %"
                      dataKey="required_score"
                      stroke="#06B6D4"
                      fill="#06B6D4"
                      fillOpacity={0.08}
                    />
                    <Tooltip />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            </ChartCard>

            <ChartCard
              title="Domain Mastery Breakdown"
              description={analysis.recommendations_summary}
            >
              <div className="h-80 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analysis.category_metrics} layout="vertical" margin={{ left: 16 }}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                    <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <YAxis dataKey="category" type="category" width={110} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="current_score" name="Readiness %" fill="#8B5CF6" radius={[0, 8, 8, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </ChartCard>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>
                Prioritized Skill Gaps ({analysis.prioritized_gaps.length})
              </CardTitle>
              <CardDescription>
                Ranked by role importance weight. Direct matches at target proficiency are complete.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {analysis.prioritized_gaps.length === 0 ? (
                <p className="text-sm text-emerald-500 font-medium py-4">
                  You meet or exceed every target skill level for {analysis.target_job_title}!
                </p>
              ) : (
                analysis.prioritized_gaps.map((gap) => (
                  <div
                    key={gap.skill}
                    className="rounded-xl border border-border p-4 flex flex-col md:flex-row md:items-center justify-between gap-4"
                  >
                    <div className="space-y-2 flex-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="font-semibold text-sm">{gap.skill}</span>
                        <span
                          className={`rounded-md border px-2 py-0.5 text-[11px] font-medium ${priorityTone(
                            gap.priority
                          )}`}
                        >
                          {gap.priority} Priority
                        </span>
                        <span className="text-xs text-muted-foreground">
                          {gap.category} · Weight {gap.importance_weight}x
                        </span>
                      </div>
                      <ProgressBar
                        value={Math.round((gap.current_level / gap.target_level) * 100)}
                        label={`Proficiency Level ${gap.current_level}/${gap.target_level}`}
                        tone={gap.priority === "High" ? "amber" : "cyan"}
                      />
                    </div>

                    <div className="flex flex-wrap gap-2 shrink-0">
                      {gap.resources.map((res) => (
                        <a
                          key={res.url}
                          href={res.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1.5 rounded-lg border border-border bg-muted/40 px-3 py-1.5 text-xs font-medium text-indigo-500 hover:border-indigo-500/40 transition-colors"
                        >
                          {res.title}
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      ))}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}

export default function SkillGapPage() {
  return (
    <AppShell title="Skill Gap Analysis">
      <Suspense fallback={<DashboardSkeleton />}>
        <SkillGapContent />
      </Suspense>
    </AppShell>
  );
}
