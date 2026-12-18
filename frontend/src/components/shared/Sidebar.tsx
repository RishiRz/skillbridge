"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  FileSearch,
  Briefcase,
  Target,
  Map,
  MessageSquareCode,
  TrendingUp,
  UserCircle,
  PanelLeftClose,
  PanelLeftOpen,
  LogOut,
  Sparkles,
  X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuth } from "@/context/AuthContext";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/resume", label: "Resume Analyzer", icon: FileSearch },
  { href: "/jobs", label: "Job Explorer", icon: Briefcase },
  { href: "/skill-gap", label: "Skill Gap", icon: Target },
  { href: "/roadmap", label: "Career Roadmap", icon: Map },
  { href: "/interview", label: "Mock Interview", icon: MessageSquareCode },
  { href: "/progress", label: "Progress Analytics", icon: TrendingUp },
  { href: "/profile", label: "Student Profile", icon: UserCircle },
];

interface SidebarProps {
  collapsed: boolean;
  onToggleCollapse: () => void;
  mobileOpen: boolean;
  onCloseMobile: () => void;
}

export function Sidebar({
  collapsed,
  onToggleCollapse,
  mobileOpen,
  onCloseMobile,
}: SidebarProps) {
  const pathname = usePathname();
  const { logout } = useAuth();

  const renderLinks = (isMobile = false) => (
    <nav aria-label="Primary Sidebar Navigation" className="flex-1 space-y-1 px-3 py-4">
      {NAV_ITEMS.map((item) => {
        const Icon = item.icon;
        const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
        return (
          <Link
            key={item.href}
            href={item.href}
            onClick={isMobile ? onCloseMobile : undefined}
            title={collapsed && !isMobile ? item.label : undefined}
            className={cn(
              "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all",
              active
                ? "bg-indigo-500/12 text-indigo-600 dark:text-indigo-400 border border-indigo-500/20"
                : "text-muted-foreground hover:bg-muted hover:text-foreground border border-transparent"
            )}
          >
            <Icon className={cn("h-4 w-4 shrink-0", active && "text-indigo-500")} />
            {(!collapsed || isMobile) && <span className="truncate">{item.label}</span>}
          </Link>
        );
      })}
    </nav>
  );

  return (
    <>
      {/* Desktop collapsible sidebar */}
      <aside
        className={cn(
          "hidden lg:flex flex-col border-r border-border bg-card/60 backdrop-blur-sm transition-all duration-200 shrink-0 sticky top-0 h-screen",
          collapsed ? "w-[74px]" : "w-64"
        )}
      >
        <div className="flex h-16 items-center justify-between px-4 border-b border-border">
          <Link href="/dashboard" className="flex items-center gap-2.5 overflow-hidden">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 via-violet-500 to-cyan-500 text-white shadow-sm">
              <Sparkles className="h-4 w-4" />
            </div>
            {!collapsed && (
              <span className="font-bold tracking-tight text-foreground">SkillBridge</span>
            )}
          </Link>
          <button
            type="button"
            onClick={onToggleCollapse}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            className="rounded-lg p-1.5 text-muted-foreground hover:bg-muted hover:text-foreground transition-colors cursor-pointer"
          >
            {collapsed ? (
              <PanelLeftOpen className="h-4 w-4" />
            ) : (
              <PanelLeftClose className="h-4 w-4" />
            )}
          </button>
        </div>

        {renderLinks(false)}

        <div className="border-t border-border p-3">
          <button
            type="button"
            onClick={logout}
            title={collapsed ? "Sign out" : undefined}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-muted-foreground hover:bg-rose-500/10 hover:text-rose-500 transition-colors cursor-pointer"
          >
            <LogOut className="h-4 w-4 shrink-0" />
            {!collapsed && <span>Sign out</span>}
          </button>
        </div>
      </aside>

      {/* Mobile slide-over drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div
            className="fixed inset-0 bg-black/50 backdrop-blur-xs"
            onClick={onCloseMobile}
            aria-hidden="true"
          />
          <aside className="fixed inset-y-0 left-0 w-72 bg-card border-r border-border flex flex-col shadow-2xl z-10">
            <div className="flex h-16 items-center justify-between px-4 border-b border-border">
              <Link href="/dashboard" onClick={onCloseMobile} className="flex items-center gap-2.5">
                <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 via-violet-500 to-cyan-500 text-white">
                  <Sparkles className="h-4 w-4" />
                </div>
                <span className="font-bold tracking-tight">SkillBridge</span>
              </Link>
              <button
                type="button"
                onClick={onCloseMobile}
                aria-label="Close navigation menu"
                className="rounded-lg p-1.5 text-muted-foreground hover:bg-muted"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            {renderLinks(true)}
            <div className="border-t border-border p-3">
              <button
                type="button"
                onClick={() => {
                  onCloseMobile();
                  logout();
                }}
                className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-muted-foreground hover:bg-rose-500/10 hover:text-rose-500 transition-colors"
              >
                <LogOut className="h-4 w-4" />
                <span>Sign out</span>
              </button>
            </div>
          </aside>
        </div>
      )}
    </>
  );
}
