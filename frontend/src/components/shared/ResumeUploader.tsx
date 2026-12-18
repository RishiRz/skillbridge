"use client";

import React, { useRef, useState } from "react";
import { UploadCloud, FileText, Loader2 } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface ResumeUploaderProps {
  onUpload: (file: File) => Promise<void>;
  uploading: boolean;
}

export function ResumeUploader({ onUpload, uploading }: ResumeUploaderProps) {
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const validateAndSubmit = async (file: File | undefined) => {
    if (!file) return;
    setError(null);
    const lower = file.name.toLowerCase();
    if (!lower.endsWith(".pdf") && !lower.endsWith(".docx")) {
      setError("Only PDF (.pdf) and Word (.docx) resumes are supported.");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError("File exceeds the 5 MB size limit.");
      return;
    }
    await onUpload(file);
  };

  return (
    <Card
      onDragOver={(e) => {
        e.preventDefault();
        setDragActive(true);
      }}
      onDragLeave={() => setDragActive(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragActive(false);
        void validateAndSubmit(e.dataTransfer.files?.[0]);
      }}
      className={cn(
        "p-8 border-2 border-dashed text-center transition-all",
        dragActive
          ? "border-indigo-500 bg-indigo-500/5"
          : "border-border hover:border-indigo-500/40"
      )}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        className="hidden"
        onChange={(e) => void validateAndSubmit(e.target.files?.[0])}
      />

      <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-500/10 text-indigo-500 mb-4">
        {uploading ? (
          <Loader2 className="h-7 w-7 animate-spin" />
        ) : (
          <UploadCloud className="h-7 w-7" />
        )}
      </div>

      <h3 className="text-base font-semibold text-foreground">
        {uploading ? "Analyzing your resume..." : "Drop your resume here or browse"}
      </h3>
      <p className="mt-1.5 text-sm text-muted-foreground max-w-md mx-auto">
        Supports <span className="font-medium text-foreground">.PDF</span> and{" "}
        <span className="font-medium text-foreground">.DOCX</span> up to 5 MB. Extracts
        technical & soft skills, education, experience, and projects automatically.
      </p>

      {error && (
        <p role="alert" className="mt-3 text-sm font-medium text-rose-500">
          {error}
        </p>
      )}

      <div className="mt-5 flex justify-center gap-3">
        <Button
          type="button"
          variant="gradient"
          disabled={uploading}
          onClick={() => inputRef.current?.click()}
        >
          <FileText className="h-4 w-4" />
          {uploading ? "Processing..." : "Select Resume File"}
        </Button>
      </div>
    </Card>
  );
}
