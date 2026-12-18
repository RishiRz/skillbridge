"use client";

import React, { useState } from "react";
import Link from "next/link";
import { motion } from "motion/react";
import {
  ArrowRight,
  BrainCircuit,
  Briefcase,
  CheckCircle2,
  ChevronDown,
  FileSearch,
  Map,
  MessageSquareCode,
  Sparkles,
  Target,
  TrendingUp,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ThemeToggle } from "@/components/shared/ThemeToggle";

const FEATURES = [
  {
    icon: FileSearch,
    title: "Resume Analyzer",
    desc: "Upload PDF or DOCX resumes to extract technical & soft skills, education, projects, and experience using hybrid NLP.",
  },
  {
    icon: Briefcase,
    title: "Weighted Job Matching",
    desc: "Compare your skill profile against benchmark roles or custom job descriptions with transparent match explanations.",
  },
  {
    icon: Target,
    title: "Skill Gap Radar",
    desc: "Visualize readiness by category with interactive radar and bar charts plus prioritized learning recommendations.",
  },
  {
    icon: Map,
    title: "Personalized Roadmaps",
    desc: "Turn missing skills into phased weekly goals with task completion tracking and curated engineering resources.",
  },
  {
    icon: MessageSquareCode,
    title: "Mock Interviews",
    desc: "Practice role-specific technical questions and receive objective concept coverage metrics alongside rubric feedback.",
  },
  {
    icon: TrendingUp,
    title: "Progress Analytics",
    desc: "Track resume iterations, skill mastery levels, completed tasks, and interview readiness trends over time.",
  },
];

const FAQS = [
  {
    q: "How does SkillBridge extract skills from my resume?",
    a: "SkillBridge parses PDF (PyMuPDF) and DOCX (python-docx) files, segments key resume sections, and runs a curated technical & soft-skill NLP pipeline with spaCy enrichment and deterministic fallback.",
  },
  {
    q: "How is the Job Match Score calculated?",
    a: "Every job role weights required skills by importance. Your base score equals matched required weight divided by total required weight, enhanced with semantic relatedness for transferable skills.",
  },
  {
    q: "Can I analyze my own target job description?",
    a: "Yes. Inside the Job Explorer, paste any real job description and SkillBridge automatically extracts its skill requirements so you can measure readiness immediately.",
  },
  {
    q: "What happens if I am a brand-new student with no uploads yet?",
    a: "Your dashboard displays an honest onboarding checklist rather than fabricated metrics, guiding you step-by-step from resume upload to roadmap generation.",
  },
];

export default function LandingPage() {
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Animated Sticky Navbar */}
      <motion.header
        initial={{ y: -12, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.3 }}
        className="sticky top-0 z-40 border-b border-border/70 bg-background/85 backdrop-blur-md"
      >
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 via-violet-500 to-cyan-500 text-white shadow-sm">
              <Sparkles className="h-4 w-4" />
            </div>
            <span className="text-base font-bold tracking-tight">SkillBridge</span>
          </Link>

          <nav aria-label="Landing navigation" className="hidden md:flex items-center gap-7 text-sm text-muted-foreground">
            <a href="#features" className="hover:text-foreground transition-colors">Features</a>
            <a href="#how-it-works" className="hover:text-foreground transition-colors">How it works</a>
            <a href="#preview" className="hover:text-foreground transition-colors">Preview</a>
            <a href="#faq" className="hover:text-foreground transition-colors">FAQ</a>
          </nav>

          <div className="flex items-center gap-2.5">
            <ThemeToggle />
            <Link href="/login">
              <Button variant="ghost" size="sm">Log in</Button>
            </Link>
            <Link href="/register">
              <Button variant="gradient" size="sm">
                Get Started
                <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
          </div>
        </div>
      </motion.header>

      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-border/60">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,rgba(99,102,241,0.14),transparent_60%)]"
        />
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 lg:py-28 relative">
          <motion.div
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
            className="mx-auto max-w-3xl text-center space-y-6"
          >
            <div className="inline-flex items-center gap-2 rounded-full border border-indigo-500/25 bg-indigo-500/10 px-3.5 py-1 text-xs font-medium text-indigo-600 dark:text-indigo-300">
              <BrainCircuit className="h-3.5 w-3.5" />
              AI-Powered Career Guidance & Skill Gap Platform
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight leading-[1.1]">
              Bridge the gap from{" "}
              <span className="bg-gradient-to-r from-indigo-500 via-violet-500 to-cyan-500 bg-clip-text text-transparent">
                student skills
              </span>{" "}
              to production careers.
            </h1>

            <p className="text-base sm:text-lg text-muted-foreground max-w-2xl mx-auto leading-relaxed">
              SkillBridge parses your resume, extracts verified technical and soft skills,
              scores your fit against real engineering roles, and builds an actionable learning
              roadmap with rubric-backed mock interviews.
            </p>

            <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
              <Link href="/register">
                <Button variant="gradient" size="lg">
                  Start Free Analysis
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link href="/login">
                <Button variant="outline" size="lg">
                  Sign In to Workspace
                </Button>
              </Link>
            </div>
          </motion.div>

          {/* Dashboard Preview Window */}
          <motion.div
            id="preview"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45, delay: 0.1 }}
            className="mt-16 mx-auto max-w-5xl"
          >
            <Card className="overflow-hidden border-indigo-500/20 shadow-2xl">
              <div className="flex items-center justify-between border-b border-border bg-muted/50 px-4 py-3">
                <div className="flex items-center gap-2">
                  <span className="h-2.5 w-2.5 rounded-full bg-rose-400" />
                  <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
                  <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" />
                  <span className="ml-2 text-xs text-muted-foreground font-mono">
                    skillbridge.app/dashboard — Interactive Preview
                  </span>
                </div>
                <span className="rounded-md bg-indigo-500/10 px-2 py-0.5 text-[11px] font-medium text-indigo-500">
                  Illustrative Sample
                </span>
              </div>

              <div className="p-6 grid grid-cols-1 md:grid-cols-3 gap-4 bg-card">
                <div className="rounded-xl border border-border p-4 space-y-2 bg-background/60">
                  <p className="text-xs text-muted-foreground uppercase tracking-wider">Skill Match Readiness</p>
                  <p className="text-3xl font-bold text-indigo-500">78%</p>
                  <p className="text-xs text-muted-foreground">Full-Stack Software Engineer</p>
                </div>
                <div className="rounded-xl border border-border p-4 space-y-2 bg-background/60">
                  <p className="text-xs text-muted-foreground uppercase tracking-wider">Extracted Skills</p>
                  <p className="text-3xl font-bold text-violet-500">14</p>
                  <p className="text-xs text-muted-foreground">11 Technical · 3 Soft Skills</p>
                </div>
                <div className="rounded-xl border border-border p-4 space-y-2 bg-background/60">
                  <p className="text-xs text-muted-foreground uppercase tracking-wider">Roadmap Progress</p>
                  <p className="text-3xl font-bold text-cyan-500">4 / 6</p>
                  <p className="text-xs text-muted-foreground">Docker & Testing in progress</p>
                </div>
              </div>
            </Card>
          </motion.div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20">
        <div className="max-w-2xl space-y-2 mb-12">
          <p className="text-xs font-semibold uppercase tracking-widest text-indigo-500">Platform Capabilities</p>
          <h2 className="text-3xl font-bold tracking-tight">Everything required to go from resume to offer-ready</h2>
          <p className="text-muted-foreground">
            Built with an explainable hybrid NLP pipeline, weighted matching engine, and persistent MongoDB Atlas workspace.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {FEATURES.map((feat) => {
            const Icon = feat.icon;
            return (
              <Card key={feat.title} className="p-6 hover:border-indigo-500/40 transition-all hover:-translate-y-0.5">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-500/10 text-indigo-500 mb-4">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-base font-semibold mb-2">{feat.title}</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">{feat.desc}</p>
              </Card>
            );
          })}
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="border-y border-border/60 bg-muted/25 py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-14 space-y-2">
            <p className="text-xs font-semibold uppercase tracking-widest text-cyan-500">Workflow</p>
            <h2 className="text-3xl font-bold tracking-tight">How SkillBridge Works</h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              {
                step: "01",
                title: "Upload Your Resume",
                desc: "Drop a PDF or DOCX resume. PyMuPDF & python-docx extract structured sections and skills in seconds.",
              },
              {
                step: "02",
                title: "Compare Target Roles",
                desc: "Match your skill inventory against industry roles or paste custom job descriptions to pinpoint exact gaps.",
              },
              {
                step: "03",
                title: "Execute Roadmap & Practice",
                desc: "Follow weekly learning milestones, check off goals, and validate knowledge with rubric mock interviews.",
              },
            ].map((item) => (
              <Card key={item.step} className="p-6 relative">
                <span className="font-mono text-xs font-bold text-indigo-500">{item.step}</span>
                <h3 className="mt-2 text-lg font-semibold">{item.title}</h3>
                <p className="mt-2 text-sm text-muted-foreground leading-relaxed">{item.desc}</p>
                <div className="mt-4 inline-flex items-center gap-1.5 text-xs font-medium text-emerald-500">
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  Synced to your profile
                </div>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" className="mx-auto max-w-3xl px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center mb-10 space-y-2">
          <p className="text-xs font-semibold uppercase tracking-widest text-violet-500">FAQ</p>
          <h2 className="text-3xl font-bold tracking-tight">Common Questions</h2>
        </div>

        <div className="space-y-3">
          {FAQS.map((faq, idx) => {
            const isOpen = openFaq === idx;
            return (
              <Card key={faq.q} className="overflow-hidden">
                <button
                  type="button"
                  onClick={() => setOpenFaq(isOpen ? null : idx)}
                  className="flex w-full items-center justify-between p-5 text-left font-medium text-sm sm:text-base cursor-pointer"
                >
                  <span>{faq.q}</span>
                  <ChevronDown
                    className={`h-4 w-4 text-muted-foreground transition-transform ${
                      isOpen ? "rotate-180" : ""
                    }`}
                  />
                </button>
                {isOpen && (
                  <div className="px-5 pb-5 text-sm text-muted-foreground leading-relaxed border-t border-border/60 pt-3">
                    {faq.a}
                  </div>
                )}
              </Card>
            );
          })}
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-10">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-muted-foreground">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-indigo-500" />
            <span className="font-semibold text-foreground">SkillBridge</span>
            <span>· B.Tech CSE Final-Year Capstone Project</span>
          </div>
          <div className="flex items-center gap-6">
            <Link href="/login" className="hover:text-foreground">Login</Link>
            <Link href="/register" className="hover:text-foreground">Register</Link>
            <Link href="/dashboard" className="hover:text-foreground">Dashboard</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
