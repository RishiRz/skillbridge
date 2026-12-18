"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Loader2, MessageSquareCode, Play, Send } from "lucide-react";
import { AppShell } from "@/components/shared/AppShell";
import { SkillBadge } from "@/components/shared/SkillBadge";
import { ProgressBar } from "@/components/shared/ProgressBar";
import { EmptyState } from "@/components/shared/EmptyState";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, Textarea } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { useToast } from "@/context/ToastContext";
import { api, ApiError } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import type { InterviewQuestion, InterviewSession } from "@/types/api";

export default function InterviewPage() {
  const { toast } = useToast();
  const [role, setRole] = useState("Full-Stack Software Engineer");
  const [difficulty, setDifficulty] = useState<"Beginner" | "Intermediate" | "Advanced">("Intermediate");
  const [questionCount, setQuestionCount] = useState("3");

  const [questions, setQuestions] = useState<InterviewQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [latestResult, setLatestResult] = useState<InterviewSession | null>(null);
  const [history, setHistory] = useState<InterviewSession[]>([]);
  const [generating, setGenerating] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const loadHistory = async () => {
      try {
        const list = await api.getInterviewHistory();
        setHistory(list);
      } catch {
        // handled silently
      }
    };
    void loadHistory();
  }, []);

  const handleStart = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    setLatestResult(null);
    try {
      const qs = await api.generateInterview({
        role,
        difficulty,
        question_count: Number(questionCount) || 3,
      });
      setQuestions(qs);
      const initAns: Record<string, string> = {};
      qs.forEach((q) => {
        initAns[q.question_id] = "";
      });
      setAnswers(initAns);
      toast(`Generated ${qs.length} interview questions for ${role}.`, "info");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Could not generate questions.", "error");
    } finally {
      setGenerating(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const missing = questions.some((q) => (answers[q.question_id] || "").trim().length < 5);
    if (missing) {
      toast("Please write at least a brief answer (5+ characters) for every question.", "error");
      return;
    }
    setSubmitting(true);
    try {
      const session = await api.submitInterview({
        role,
        difficulty,
        questions,
        answers: questions.map((q) => ({
          question_id: q.question_id,
          answer: answers[q.question_id] || "",
        })),
      });
      setLatestResult(session);
      setHistory((prev) => [session, ...prev]);
      setQuestions([]);
      toast(`Interview evaluated! Overall rubric score: ${session.overall_score}%`, "success");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Evaluation failed.", "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppShell title="Mock Interview Practice">
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Configure Mock Interview Session</CardTitle>
            <CardDescription>
              Evaluates written answers with transparent objective metrics (word count & concept coverage) alongside rubric coaching.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleStart} className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-end">
              <div className="space-y-1.5 sm:col-span-2">
                <label htmlFor="iv-role" className="text-xs font-medium text-muted-foreground">Career Role</label>
                <Select id="iv-role" value={role} onChange={(e) => setRole(e.target.value)}>
                  <option>Full-Stack Software Engineer</option>
                  <option>Backend Engineer</option>
                  <option>AI / ML Engineer</option>
                  <option>Frontend Engineer</option>
                </Select>
              </div>
              <div className="space-y-1.5">
                <label htmlFor="iv-diff" className="text-xs font-medium text-muted-foreground">Difficulty</label>
                <Select
                  id="iv-diff"
                  value={difficulty}
                  onChange={(e) => setDifficulty(e.target.value as "Beginner" | "Intermediate" | "Advanced")}
                >
                  <option value="Beginner">Beginner</option>
                  <option value="Intermediate">Intermediate</option>
                  <option value="Advanced">Advanced</option>
                </Select>
              </div>
              <div className="space-y-1.5">
                <label htmlFor="iv-cnt" className="text-xs font-medium text-muted-foreground">Questions</label>
                <div className="flex gap-2">
                  <Select id="iv-cnt" value={questionCount} onChange={(e) => setQuestionCount(e.target.value)}>
                    <option value="2">2</option>
                    <option value="3">3</option>
                    <option value="4">4</option>
                  </Select>
                  <Button type="submit" variant="gradient" disabled={generating} className="shrink-0">
                    {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
                    Start
                  </Button>
                </div>
              </div>
            </form>
          </CardContent>
        </Card>

        {questions.length > 0 && (
          <form onSubmit={handleSubmit} className="space-y-4">
            {questions.map((q, idx) => (
              <Card key={q.question_id} className="p-5 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-semibold uppercase tracking-wider text-indigo-500">
                    Question {idx + 1} · {q.topic}
                  </span>
                </div>
                <p className="font-medium text-sm sm:text-base">{q.question}</p>
                <div className="text-xs text-muted-foreground">
                  Rubric checks: {q.rubric_criteria.join(" · ")}
                </div>
                <Textarea
                  required
                  value={answers[q.question_id] || ""}
                  onChange={(e) =>
                    setAnswers((prev) => ({ ...prev, [q.question_id]: e.target.value }))
                  }
                  placeholder="Write a structured explanation with technical terms and concrete reasoning..."
                />
              </Card>
            ))}

            <Button type="submit" variant="gradient" size="lg" disabled={submitting}>
              {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
              Submit & Evaluate Answers
            </Button>
          </form>
        )}

        {latestResult && (
          <Card className="border-indigo-500/30">
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <CardTitle>Evaluation Results — {latestResult.role}</CardTitle>
                  <CardDescription>{latestResult.summary_feedback}</CardDescription>
                </div>
                <span className="text-2xl font-bold text-indigo-500">
                  {latestResult.overall_score}%
                </span>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              {latestResult.results.map((item) => (
                <div key={item.question_id} className="rounded-xl border border-border p-4 space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-semibold">{item.topic}</span>
                    <span className="text-sm font-bold text-cyan-500">{item.rubric_score}%</span>
                  </div>
                  <ProgressBar value={item.rubric_score} showValue={false} tone="cyan" />
                  <div className="text-xs text-muted-foreground flex flex-wrap gap-3">
                    <span>
                      Objective Word Count:{" "}
                      <strong className="text-foreground">{String(item.objective_metrics.word_count)}</strong>
                    </span>
                    <span>
                      Keyword Coverage:{" "}
                      <strong className="text-foreground">
                        {String(item.objective_metrics.keyword_coverage_percent)}%
                      </strong>
                    </span>
                    <span>
                      Structured Reasoning:{" "}
                      <strong className="text-foreground">
                        {item.objective_metrics.has_structured_reasoning ? "Detected" : "Not detected"}
                      </strong>
                    </span>
                  </div>
                  <p className="text-sm text-foreground bg-muted/40 rounded-lg p-3">
                    <strong className="text-indigo-500">Rubric Coaching:</strong> {item.ai_feedback}
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {item.matched_concepts.map((c) => (
                      <SkillBadge key={c} label={`Covered: ${c}`} variant="matched" />
                    ))}
                    {item.missing_concepts.slice(0, 4).map((c) => (
                      <SkillBadge key={c} label={`Missed: ${c}`} variant="missing" />
                    ))}
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        )}

        <Card>
          <CardHeader>
            <CardTitle>Interview History ({history.length})</CardTitle>
            <CardDescription>Past mock sessions stored in MongoDB</CardDescription>
          </CardHeader>
          <CardContent>
            {history.length === 0 ? (
              <EmptyState
                icon={MessageSquareCode}
                title="No interview sessions yet"
                description="Start a session above to practice explaining engineering concepts and build interview history."
              />
            ) : (
              <div className="space-y-3">
                {history.map((session) => (
                  <div
                    key={session.id}
                    onClick={() => setLatestResult(session)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(e) => e.key === "Enter" && setLatestResult(session)}
                    className="flex items-center justify-between rounded-xl border border-border p-4 hover:border-indigo-500/40 cursor-pointer transition-colors"
                  >
                    <div className="flex items-center gap-3">
                      <CheckCircle2 className="h-5 w-5 text-indigo-500 shrink-0" />
                      <div>
                        <p className="text-sm font-semibold">{session.role}</p>
                        <p className="text-xs text-muted-foreground">
                          {session.difficulty} · {session.results.length} questions ·{" "}
                          {formatDate(session.created_at)}
                        </p>
                      </div>
                    </div>
                    <span className="text-base font-bold text-indigo-500">
                      {session.overall_score}%
                    </span>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
