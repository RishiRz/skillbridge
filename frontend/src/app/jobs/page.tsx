"use client";

import React, { useEffect, useMemo, useState } from "react";
import { Plus, Search, Loader2, Briefcase } from "lucide-react";
import { AppShell } from "@/components/shared/AppShell";
import { JobCard } from "@/components/shared/JobCard";
import { EmptyState } from "@/components/shared/EmptyState";
import { LoadingSkeleton } from "@/components/shared/LoadingSkeleton";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select, Textarea } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { useToast } from "@/context/ToastContext";
import { api, ApiError } from "@/lib/api";
import type { JobMatch, JobRole } from "@/types/api";

export default function JobsPage() {
  const { toast } = useToast();
  const [jobs, setJobs] = useState<JobRole[]>([]);
  const [matches, setMatches] = useState<Record<string, JobMatch>>({});
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All");
  const [sortBy, setSortBy] = useState<"score_desc" | "score_asc" | "title">("score_desc");

  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState("");
  const [company, setCompany] = useState("");
  const [jobCategory, setJobCategory] = useState("Full-Stack");
  const [location, setLocation] = useState("Remote");
  const [description, setDescription] = useState("");
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    let active = true;
    Promise.all([api.listJobs(), api.matchAllJobs("score_desc")])
      .then(([jobList, matchList]) => {
        if (!active) return;
        setJobs(jobList);
        const map: Record<string, JobMatch> = {};
        matchList.forEach((m) => {
          map[m.job_id] = m;
        });
        setMatches(map);
      })
      .catch((err) => {
        if (active) toast(err instanceof ApiError ? err.message : "Failed to load jobs.", "error");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [toast]);

  const handleCreateJob = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    try {
      const created = await api.createJob({
        title,
        company: company || "Custom Target",
        category: jobCategory,
        experience_level: "Entry Level / New Grad",
        location,
        description,
      });
      const match = await api.matchJob(created.id);
      setJobs((prev) => [created, ...prev]);
      setMatches((prev) => ({ ...prev, [created.id]: match }));
      setTitle("");
      setCompany("");
      setDescription("");
      setShowForm(false);
      toast(`Added "${created.title}" and calculated your match (${match.match_score}%).`, "success");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Failed to create job.", "error");
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteJob = async (jobId: string) => {
    try {
      await api.deleteJob(jobId);
      setJobs((prev) => prev.filter((j) => j.id !== jobId));
      toast("Custom job role removed.", "info");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Could not delete job.", "error");
    }
  };

  const handleRecalc = async (jobId: string) => {
    try {
      const updated = await api.matchJob(jobId);
      setMatches((prev) => ({ ...prev, [jobId]: updated }));
      toast(`Updated match score: ${updated.match_score}%`, "success");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Match calculation failed.", "error");
    }
  };

  const categories = useMemo(
    () => ["All", ...Array.from(new Set(jobs.map((j) => j.category)))],
    [jobs]
  );

  const filteredJobs = useMemo(() => {
    const q = search.trim().toLowerCase();
    const list = jobs.filter((job) => {
      if (category !== "All" && job.category !== category) return false;
      if (
        q &&
        !job.title.toLowerCase().includes(q) &&
        !job.description.toLowerCase().includes(q) &&
        !job.company.toLowerCase().includes(q)
      ) {
        return false;
      }
      return true;
    });

    list.sort((a, b) => {
      const scoreA = matches[a.id]?.match_score ?? 0;
      const scoreB = matches[b.id]?.match_score ?? 0;
      if (sortBy === "score_desc") return scoreB - scoreA;
      if (sortBy === "score_asc") return scoreA - scoreB;
      return a.title.localeCompare(b.title);
    });
    return list;
  }, [jobs, matches, category, search, sortBy]);

  return (
    <AppShell title="Job Explorer & Matching">
      <div className="space-y-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
          <div className="flex flex-1 flex-wrap items-center gap-2.5">
            <div className="relative flex-1 min-w-[220px] max-w-md">
              <Search className="h-4 w-4 text-muted-foreground absolute left-3 top-3" />
              <Input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search roles, skills, or companies..."
                className="pl-9"
              />
            </div>

            <Select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="w-44"
              aria-label="Filter by category"
            >
              {categories.map((cat) => (
                <option key={cat}>{cat}</option>
              ))}
            </Select>

            <Select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as "score_desc" | "score_asc" | "title")}
              className="w-48"
              aria-label="Sort job matches"
            >
              <option value="score_desc">Highest Match Score</option>
              <option value="score_asc">Lowest Match Score</option>
              <option value="title">Title (A–Z)</option>
            </Select>
          </div>

          <Button variant="gradient" onClick={() => setShowForm((v) => !v)}>
            <Plus className="h-4 w-4" />
            {showForm ? "Close Form" : "Add Job Description"}
          </Button>
        </div>

        {showForm && (
          <Card>
            <CardHeader>
              <CardTitle>Analyze a Custom Job Description</CardTitle>
              <CardDescription>
                Paste a real job posting. SkillBridge automatically extracts required technical and soft skills.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleCreateJob} className="space-y-4">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                  <Input
                    required
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="Role Title (e.g. Junior Backend Dev)"
                  />
                  <Input
                    value={company}
                    onChange={(e) => setCompany(e.target.value)}
                    placeholder="Company Name"
                  />
                  <Select value={jobCategory} onChange={(e) => setJobCategory(e.target.value)}>
                    <option>Full-Stack</option>
                    <option>Backend</option>
                    <option>Frontend</option>
                    <option>AI & Data</option>
                    <option>Cloud & DevOps</option>
                    <option>Core Engineering</option>
                  </Select>
                  <Input
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    placeholder="Location"
                  />
                </div>
                <Textarea
                  required
                  minLength={20}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Paste the full job requirements (e.g., Looking for Python, FastAPI, Docker, MongoDB, REST APIs, Automated Testing, and strong Communication skills...)"
                />
                <Button type="submit" variant="gradient" disabled={creating}>
                  {creating && <Loader2 className="h-4 w-4 animate-spin" />}
                  Extract Requirements & Compute Match
                </Button>
              </form>
            </CardContent>
          </Card>
        )}

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {Array.from({ length: 4 }).map((_, i) => (
              <LoadingSkeleton key={i} className="h-56 w-full rounded-2xl" />
            ))}
          </div>
        ) : filteredJobs.length === 0 ? (
          <EmptyState
            icon={Briefcase}
            title="No matching roles found"
            description="Try clearing your search filter or add a custom job description above."
          />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {filteredJobs.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                match={matches[job.id]}
                onDelete={handleDeleteJob}
                onRunMatch={handleRecalc}
              />
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
