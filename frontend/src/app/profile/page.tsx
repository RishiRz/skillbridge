"use client";

import React, { useEffect, useState } from "react";
import { Loader2, Plus, Save, UserCircle } from "lucide-react";
import { AppShell } from "@/components/shared/AppShell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select, Textarea } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { SkillBadge } from "@/components/shared/SkillBadge";
import { useAuth } from "@/context/AuthContext";
import { useToast } from "@/context/ToastContext";
import { api, ApiError } from "@/lib/api";
import type { UserProfile, UserSkill } from "@/types/api";

function ProfileEditor({
  initialUser,
  onSaved,
}: {
  initialUser: UserProfile;
  onSaved: () => Promise<void>;
}) {
  const { toast } = useToast();
  const [fullName, setFullName] = useState(initialUser.full_name || "");
  const [targetRole, setTargetRole] = useState(
    initialUser.target_role || "Full-Stack Software Engineer"
  );
  const [university, setUniversity] = useState(initialUser.university || "");
  const [graduationYear, setGraduationYear] = useState(
    String(initialUser.graduation_year || 2026)
  );
  const [bio, setBio] = useState(initialUser.bio || "");
  const [githubUrl, setGithubUrl] = useState(initialUser.github_url || "");
  const [linkedinUrl, setLinkedinUrl] = useState(initialUser.linkedin_url || "");
  const [saving, setSaving] = useState(false);

  const [skills, setSkills] = useState<UserSkill[]>([]);
  const [newSkill, setNewSkill] = useState("");
  const [skillType, setSkillType] = useState<"technical" | "soft">("technical");
  const [proficiency, setProficiency] = useState("3");
  const [addingSkill, setAddingSkill] = useState(false);

  useEffect(() => {
    let active = true;
    api
      .getMySkills()
      .then((list) => {
        if (active) setSkills(list);
      })
      .catch(() => {
        // handled silently
      });
    return () => {
      active = false;
    };
  }, []);

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.updateProfile({
        full_name: fullName,
        target_role: targetRole,
        university,
        graduation_year: Number(graduationYear) || 2026,
        bio,
        github_url: githubUrl,
        linkedin_url: linkedinUrl,
      });
      await onSaved();
      toast("Student profile saved.", "success");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Failed to save profile.", "error");
    } finally {
      setSaving(false);
    }
  };

  const handleAddSkill = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSkill.trim()) return;
    setAddingSkill(true);
    try {
      await api.upsertSkill({
        skill_name: newSkill.trim(),
        skill_type: skillType,
        proficiency: Number(proficiency),
      });
      setNewSkill("");
      const updatedList = await api.getMySkills();
      setSkills(updatedList);
      toast("Skill saved to your inventory.", "success");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Failed to add skill.", "error");
    } finally {
      setAddingSkill(false);
    }
  };

  const handleDeleteSkill = async (id: string) => {
    try {
      await api.deleteSkill(id);
      setSkills((prev) => prev.filter((s) => s.id !== id));
      toast("Skill removed.", "info");
    } catch (err) {
      toast(err instanceof ApiError ? err.message : "Failed to delete skill.", "error");
    }
  };

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
      <Card className="lg:col-span-2">
        <CardHeader>
          <div className="flex items-center gap-2">
            <UserCircle className="h-5 w-5 text-indigo-500" />
            <CardTitle>Academic & Career Details</CardTitle>
          </div>
          <CardDescription>
            Keep your target career role and academic background updated.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSaveProfile} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label htmlFor="p-name" className="text-sm font-medium">Full Name</label>
                <Input
                  id="p-name"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                />
              </div>
              <div className="space-y-1.5">
                <label htmlFor="p-role" className="text-sm font-medium">Target Career Role</label>
                <Select
                  id="p-role"
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                >
                  <option>Full-Stack Software Engineer</option>
                  <option>Backend Engineer (Python & FastAPI)</option>
                  <option>AI / ML Engineer</option>
                  <option>Frontend Engineer (React & Next.js)</option>
                  <option>Cloud & DevOps Engineer</option>
                  <option>Software Development Engineer (SDE-1)</option>
                </Select>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label htmlFor="p-uni" className="text-sm font-medium">University / College</label>
                <Input
                  id="p-uni"
                  value={university}
                  onChange={(e) => setUniversity(e.target.value)}
                  placeholder="Department of CSE"
                />
              </div>
              <div className="space-y-1.5">
                <label htmlFor="p-grad" className="text-sm font-medium">Graduation Year</label>
                <Input
                  id="p-grad"
                  type="number"
                  min={2020}
                  max={2035}
                  value={graduationYear}
                  onChange={(e) => setGraduationYear(e.target.value)}
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <label htmlFor="p-bio" className="text-sm font-medium">Career Summary</label>
              <Textarea
                id="p-bio"
                value={bio}
                onChange={(e) => setBio(e.target.value)}
                placeholder="Briefly describe your strengths, coursework, and projects..."
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label htmlFor="p-gh" className="text-sm font-medium">GitHub URL</label>
                <Input
                  id="p-gh"
                  value={githubUrl}
                  onChange={(e) => setGithubUrl(e.target.value)}
                  placeholder="https://github.com/username"
                />
              </div>
              <div className="space-y-1.5">
                <label htmlFor="p-li" className="text-sm font-medium">LinkedIn URL</label>
                <Input
                  id="p-li"
                  value={linkedinUrl}
                  onChange={(e) => setLinkedinUrl(e.target.value)}
                  placeholder="https://linkedin.com/in/username"
                />
              </div>
            </div>

            <Button type="submit" variant="gradient" disabled={saving}>
              {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
              Save Changes
            </Button>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Skill Inventory ({skills.length})</CardTitle>
          <CardDescription>
            Auto-synced from resumes or managed manually here.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <form onSubmit={handleAddSkill} className="space-y-2.5">
            <Input
              value={newSkill}
              onChange={(e) => setNewSkill(e.target.value)}
              placeholder="e.g., Python, Docker, Communication"
              aria-label="Skill name"
            />
            <div className="grid grid-cols-2 gap-2">
              <Select
                value={skillType}
                onChange={(e) => setSkillType(e.target.value as "technical" | "soft")}
                aria-label="Skill type"
              >
                <option value="technical">Technical</option>
                <option value="soft">Soft Skill</option>
              </Select>
              <Select
                value={proficiency}
                onChange={(e) => setProficiency(e.target.value)}
                aria-label="Proficiency level"
              >
                <option value="1">Level 1 (Novice)</option>
                <option value="2">Level 2 (Basic)</option>
                <option value="3">Level 3 (Intermediate)</option>
                <option value="4">Level 4 (Advanced)</option>
                <option value="5">Level 5 (Expert)</option>
              </Select>
            </div>
            <Button type="submit" variant="secondary" className="w-full" disabled={addingSkill}>
              <Plus className="h-4 w-4" />
              Add / Update Skill
            </Button>
          </form>

          <div className="flex flex-wrap gap-1.5 pt-2 max-h-80 overflow-y-auto">
            {skills.length === 0 ? (
              <p className="text-xs text-muted-foreground">No skills added yet.</p>
            ) : (
              skills.map((sk) => (
                <SkillBadge
                  key={sk.id}
                  label={`${sk.skill_name} · L${sk.proficiency}`}
                  variant={sk.skill_type === "soft" ? "soft" : "technical"}
                  onRemove={() => void handleDeleteSkill(sk.id)}
                />
              ))
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

export default function ProfilePage() {
  const { user, refreshUser } = useAuth();
  return (
    <AppShell title="Student Profile">
      {user && <ProfileEditor key={user.id} initialUser={user} onSaved={refreshUser} />}
    </AppShell>
  );
}
