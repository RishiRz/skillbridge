"use client";

import React, { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { Bell, Sparkles, FileText, Target } from "lucide-react";
import { Button } from "@/components/ui/button";

interface NotificationDropdownProps {
  targetRole?: string;
}

export function NotificationDropdown({ targetRole }: NotificationDropdownProps) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onClickOutside = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", onClickOutside);
    return () => document.removeEventListener("mousedown", onClickOutside);
  }, []);

  return (
    <div ref={ref} className="relative">
      <Button
        variant="ghost"
        size="icon"
        onClick={() => setOpen((v) => !v)}
        aria-label="Open notifications"
        aria-expanded={open}
        className="relative"
      >
        <Bell className="h-4 w-4" />
        <span className="absolute top-2 right-2 h-2 w-2 rounded-full bg-cyan-500" />
      </Button>

      {open && (
        <div className="absolute right-0 mt-2 w-80 rounded-2xl border border-border bg-card p-3 shadow-xl z-50">
          <div className="flex items-center justify-between px-2 py-1.5 border-b border-border mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              Career Reminders
            </span>
            <span className="text-[11px] text-indigo-500 font-medium">Live Workspace</span>
          </div>
          <div className="space-y-1.5">
            <Link
              href="/resume"
              onClick={() => setOpen(false)}
              className="flex items-start gap-3 rounded-xl p-2 hover:bg-muted transition-colors"
            >
              <FileText className="h-4 w-4 text-indigo-500 mt-0.5 shrink-0" />
              <div className="text-xs">
                <p className="font-medium text-foreground">Keep your resume fresh</p>
                <p className="text-muted-foreground">Upload a PDF or DOCX to sync new skills.</p>
              </div>
            </Link>
            <Link
              href="/skill-gap"
              onClick={() => setOpen(false)}
              className="flex items-start gap-3 rounded-xl p-2 hover:bg-muted transition-colors"
            >
              <Target className="h-4 w-4 text-violet-500 mt-0.5 shrink-0" />
              <div className="text-xs">
                <p className="font-medium text-foreground">
                  Target: {targetRole || "Set target role"}
                </p>
                <p className="text-muted-foreground">Review prioritized gaps & learning links.</p>
              </div>
            </Link>
            <Link
              href="/interview"
              onClick={() => setOpen(false)}
              className="flex items-start gap-3 rounded-xl p-2 hover:bg-muted transition-colors"
            >
              <Sparkles className="h-4 w-4 text-cyan-500 mt-0.5 shrink-0" />
              <div className="text-xs">
                <p className="font-medium text-foreground">Practice mock interview</p>
                <p className="text-muted-foreground">Test your readiness with rubric feedback.</p>
              </div>
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
