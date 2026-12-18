import React from "react";
import Link from "next/link";
import { Briefcase, MapPin, ArrowRight, Trash2 } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { SkillBadge } from "@/components/shared/SkillBadge";
import { ProgressBar } from "@/components/shared/ProgressBar";
import type { JobMatch, JobRole } from "@/types/api";

interface JobCardProps {
  job: JobRole;
  match?: JobMatch;
  onDelete?: (jobId: string) => void;
  onRunMatch?: (jobId: string) => void;
}

export function JobCard({ job, match, onDelete, onRunMatch }: JobCardProps) {
  const score = match?.match_score ?? 0;

  return (
    <Card className="p-5 flex flex-col justify-between gap-4 hover:border-indigo-500/40 transition-colors">
      <div className="space-y-3">
        <div className="flex items-start justify-between gap-3">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="text-base font-semibold text-foreground">{job.title}</h3>
              {job.is_demo && (
                <span className="rounded-md bg-indigo-500/10 px-2 py-0.5 text-[11px] font-medium text-indigo-500 border border-indigo-500/20">
                  Benchmark
                </span>
              )}
            </div>
            <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
              <span className="inline-flex items-center gap-1">
                <Briefcase className="h-3.5 w-3.5" />
                {job.company}
              </span>
              <span className="inline-flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5" />
                {job.location}
              </span>
              <span className="rounded-md bg-muted px-2 py-0.5">{job.category}</span>
            </div>
          </div>

          {!job.is_demo && onDelete && (
            <button
              type="button"
              onClick={() => onDelete(job.id)}
              aria-label={`Delete ${job.title}`}
              className="rounded-lg p-1.5 text-muted-foreground hover:bg-rose-500/10 hover:text-rose-500 transition-colors cursor-pointer"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          )}
        </div>

        <p className="text-sm text-muted-foreground line-clamp-2">{job.description}</p>

        {match && (
          <div className="space-y-2 pt-1">
            <ProgressBar
              value={score}
              label="Match Readiness"
              tone={score >= 70 ? "emerald" : score >= 45 ? "cyan" : "amber"}
            />
            <p className="text-xs text-muted-foreground">{match.explanation}</p>
          </div>
        )}

        <div className="flex flex-wrap gap-1.5 pt-1">
          {match ? (
            <>
              {match.matched_skills.slice(0, 4).map((s) => (
                <SkillBadge key={s} label={s} variant="matched" />
              ))}
              {match.semantic_matched_skills.slice(0, 2).map((s) => (
                <SkillBadge key={s} label={`${s} (~)`} variant="semantic" />
              ))}
              {match.missing_skills.slice(0, 3).map((s) => (
                <SkillBadge key={s} label={`Missing: ${s}`} variant="missing" />
              ))}
            </>
          ) : (
            job.required_skills.slice(0, 6).map((req) => (
              <SkillBadge key={req.name} label={req.name} variant="technical" />
            ))
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-border">
        {onRunMatch && (
          <Button variant="secondary" size="sm" onClick={() => onRunMatch(job.id)}>
            Recalculate Match
          </Button>
        )}
        <Link href={`/skill-gap?jobId=${job.id}`} className="ml-auto">
          <Button variant="outline" size="sm">
            Analyze Skill Gap
            <ArrowRight className="h-3.5 w-3.5" />
          </Button>
        </Link>
      </div>
    </Card>
  );
}
