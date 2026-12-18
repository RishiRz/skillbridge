"use client";

import React from "react";
import Link from "next/link";
import { Menu, Upload } from "lucide-react";
import { Button } from "@/components/ui/button";
import { NotificationDropdown } from "@/components/shared/NotificationDropdown";
import { ThemeToggle } from "@/components/shared/ThemeToggle";
import { useAuth } from "@/context/AuthContext";

interface NavbarProps {
  title: string;
  onOpenMobileMenu: () => void;
}

export function Navbar({ title, onOpenMobileMenu }: NavbarProps) {
  const { user } = useAuth();

  const initials =
    user?.full_name
      ?.split(" ")
      .map((p) => p[0])
      .slice(0, 2)
      .join("")
      .toUpperCase() || "SB";

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-border bg-background/85 backdrop-blur-md px-4 sm:px-6">
      <div className="flex items-center gap-3">
        <Button
          variant="ghost"
          size="icon"
          onClick={onOpenMobileMenu}
          aria-label="Open navigation menu"
          className="lg:hidden"
        >
          <Menu className="h-5 w-5" />
        </Button>
        <div>
          <h1 className="text-base sm:text-lg font-semibold tracking-tight text-foreground">
            {title}
          </h1>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <Link href="/resume" className="hidden sm:inline-flex">
          <Button variant="outline" size="sm">
            <Upload className="h-3.5 w-3.5" />
            Upload Resume
          </Button>
        </Link>

        <ThemeToggle />

        <NotificationDropdown targetRole={user?.target_role} />

        <Link
          href="/profile"
          className="ml-1 flex items-center gap-2.5 rounded-xl border border-border bg-card px-2.5 py-1.5 hover:border-indigo-500/40 transition-colors"
        >
          <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-gradient-to-br from-indigo-500 to-violet-500 text-xs font-bold text-white">
            {initials}
          </span>
          <span className="hidden md:block text-xs font-medium text-foreground max-w-[120px] truncate">
            {user?.full_name}
          </span>
        </Link>
      </div>
    </header>
  );
}
