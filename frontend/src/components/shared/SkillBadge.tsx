import React from "react";
import { X } from "lucide-react";
import { cn } from "@/lib/utils";

interface SkillBadgeProps {
  label: string;
  variant?: "matched" | "semantic" | "missing" | "technical" | "soft" | "neutral";
  onRemove?: () => void;
  className?: string;
}

const variantClasses = {
  matched:
    "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/25",
  semantic:
    "bg-cyan-500/10 text-cyan-600 dark:text-cyan-400 border-cyan-500/25",
  missing:
    "bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/25",
  technical:
    "bg-indigo-500/10 text-indigo-600 dark:text-indigo-300 border-indigo-500/25",
  soft:
    "bg-violet-500/10 text-violet-600 dark:text-violet-300 border-violet-500/25",
  neutral:
    "bg-muted text-muted-foreground border-border",
};

export function SkillBadge({
  label,
  variant = "neutral",
  onRemove,
  className,
}: SkillBadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-medium",
        variantClasses[variant],
        className
      )}
    >
      <span>{label}</span>
      {onRemove && (
        <button
          type="button"
          onClick={onRemove}
          aria-label={`Remove ${label}`}
          className="opacity-70 hover:opacity-100 transition-opacity cursor-pointer"
        >
          <X className="h-3 w-3" />
        </button>
      )}
    </span>
  );
}
