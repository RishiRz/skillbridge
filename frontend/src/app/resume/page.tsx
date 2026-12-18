"use client";

import React, { useEffect, useState } from "react";
import { Briefcase, FileText, GraduationCap, FolderGit2, Trash2 } from "lucide-react";
import { AppShell } from "@/components/shared/AppShell";
import { ResumeUploader } from "@/components/shared/ResumeUploader";
import { SkillBadge } from "@/components/shared/SkillBadge";
import { EmptyState } from "@/components/shared/EmptyState";
import { LoadingSkeleton } from "@/components/shared/LoadingSkeleton";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useToast } from "@/context/ToastContext";
import { api, ApiError } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import type { ResumeAnalysis } from "@/types/api";

export default function ResumePage() {
  const { toast } = useToast();
  const [resumes, setResumes] = useState<ResumeAnalysis[]>([]);
  const [selected, setSelected] = useState<ResumeAnalysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    let active = true;
    api
      .listResumes()
      .then((list) => {
        if (!active) return;
        setResumes(list);
        setSelected(list[0] ?? null);
      })
      .catch((err) => {
        if (active) toast(err instanceof ApiError ? err.message : "Failed to load resumes.", "error");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [toast]);

  const handleUpload = async (file: File) => {
    setUploading(true);
    try {
      const result = await api.uploadResume(file);
      setResumes((prev) => [result, ...prev]);
      setSelected(result);
      toast(
        `Extracted ${result.technical_skills.length + result.soft_skills.length} skills from ${result.filename}`,
        "success"
      );
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Resume analysis failed.", "error");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.deleteResume(id);
      const next = resumes.filter((r) => r.id !== id);
      setResumes(next);
      if (selected?.id === id) {
        setSelected(next[0] ?? null);
      }
      toast("Resume analysis deleted.", "info");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Failed to delete resume.", "error");
    }
  };

  return (
    <AppShell title="Resume Analyzer">
      <div className="space-y-6">
        <ResumeUploader onUpload={handleUpload} uploading={uploading} />

        {loading ? (
          <LoadingSkeleton className="h-64 w-full rounded-2xl" />
        ) : resumes.length === 0 ? (
          <EmptyState
            icon={FileText}
            title="No resumes analyzed yet"
            description="Upload a PDF or DOCX resume above to extract technical & soft skills, education, projects, and experience."
          />
        ) : (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            {/* History Sidebar */}
            <Card className="h-fit">
              <CardHeader>
                <CardTitle>Analysis History ({resumes.length})</CardTitle>
                <CardDescription>Select a parsed resume to inspect details</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2.5">
                {resumes.map((r) => (
                  <div
                    key={r.id}
                    onClick={() => setSelected(r)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(e) => e.key === "Enter" && setSelected(r)}
                    className={`flex items-center justify-between gap-2 rounded-xl border p-3 cursor-pointer transition-colors ${
                      selected?.id === r.id
                        ? "border-indigo-500 bg-indigo-500/10"
                        : "border-border hover:bg-muted/50"
                    }`}
                  >
                    <div className="min-w-0">
                      <p className="text-sm font-medium truncate">{r.filename}</p>
                      <p className="text-xs text-muted-foreground">
                        {r.file_type} · {r.technical_skills.length + r.soft_skills.length} skills ·{" "}
                        {formatDate(r.created_at)}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        void handleDelete(r.id);
                      }}
                      aria-label={`Delete ${r.filename}`}
                      className="rounded-lg p-1.5 text-muted-foreground hover:bg-rose-500/10 hover:text-rose-500 cursor-pointer"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                ))}
              </CardContent>
            </Card>

            {/* Detailed Analysis View */}
            {selected && (
              <div className="lg:col-span-2 space-y-6">
                <Card>
                  <CardHeader>
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <CardTitle>{selected.filename}</CardTitle>
                        <CardDescription>
                          {selected.word_count} words · Mode:{" "}
                          <span className="font-mono text-indigo-500">
                            {selected.extraction_engine.active_mode}
                          </span>
                        </CardDescription>
                      </div>
                      <span className="rounded-lg border border-border bg-muted px-2.5 py-1 text-xs font-medium">
                        {selected.file_type}
                      </span>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-5">
                    <p className="text-sm text-muted-foreground leading-relaxed">
                      {selected.summary}
                    </p>

                    <div className="space-y-2">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                        Technical Skills ({selected.technical_skills.length})
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {selected.technical_skills.length > 0 ? (
                          selected.technical_skills.map((skill) => (
                            <SkillBadge key={skill} label={skill} variant="technical" />
                          ))
                        ) : (
                          <span className="text-xs text-muted-foreground">None detected</span>
                        )}
                      </div>
                    </div>

                    <div className="space-y-2">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                        Soft Skills ({selected.soft_skills.length})
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {selected.soft_skills.length > 0 ? (
                          selected.soft_skills.map((skill) => (
                            <SkillBadge key={skill} label={skill} variant="soft" />
                          ))
                        ) : (
                          <span className="text-xs text-muted-foreground">None detected</span>
                        )}
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <Card className="p-4 space-y-2">
                    <div className="flex items-center gap-2 text-sm font-semibold">
                      <GraduationCap className="h-4 w-4 text-indigo-500" />
                      Education
                    </div>
                    {selected.education.length > 0 ? (
                      <ul className="space-y-1.5 text-xs text-muted-foreground list-disc pl-4">
                        {selected.education.map((item, i) => (
                          <li key={i}>{item}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-muted-foreground">No education lines matched.</p>
                    )}
                  </Card>

                  <Card className="p-4 space-y-2">
                    <div className="flex items-center gap-2 text-sm font-semibold">
                      <Briefcase className="h-4 w-4 text-cyan-500" />
                      Experience
                    </div>
                    {selected.experience.length > 0 ? (
                      <ul className="space-y-1.5 text-xs text-muted-foreground list-disc pl-4">
                        {selected.experience.map((item, i) => (
                          <li key={i}>{item}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-muted-foreground">No experience lines matched.</p>
                    )}
                  </Card>

                  <Card className="p-4 space-y-2">
                    <div className="flex items-center gap-2 text-sm font-semibold">
                      <FolderGit2 className="h-4 w-4 text-violet-500" />
                      Projects
                    </div>
                    {selected.projects.length > 0 ? (
                      <ul className="space-y-1.5 text-xs text-muted-foreground list-disc pl-4">
                        {selected.projects.map((item, i) => (
                          <li key={i}>{item}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-muted-foreground">No project lines matched.</p>
                    )}
                  </Card>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
}
