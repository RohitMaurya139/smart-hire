"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  Briefcase,
  CalendarClock,
  FileSearch,
  KanbanSquare,
  LayoutDashboard,
  Mail,
  Moon,
  Search,
  Settings,
  Sparkles,
  Sun,
  UserCheck,
  Users,
  UsersRound,
  X,
} from "lucide-react";

import { useTheme } from "@/components/theme/theme-provider";
import { cn } from "@/lib/utils";

interface CommandItem {
  id: string;
  label: string;
  group: string;
  hint: string;
  icon: React.ComponentType<{ className?: string }>;
  action: () => void;
}

export function CommandPalette({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  const router = useRouter();
  const { theme, toggleTheme } = useTheme();
  const [query, setQuery] = useState("");
  const [activeIndex, setActiveIndex] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  const items: CommandItem[] = useMemo(() => {
    const go = (href: string) => () => {
      router.push(href);
      onClose();
    };
    return [
      { id: "overview", label: "Overview Dashboard", group: "Navigate", hint: "KPIs & activity", icon: LayoutDashboard, action: go("/dashboard") },
      { id: "jobs", label: "Jobs", group: "Navigate", hint: "Manage openings & rediscover talent", icon: Briefcase, action: go("/dashboard/jobs") },
      { id: "candidates", label: "Candidates", group: "Navigate", hint: "Browse profiles & filters", icon: Users, action: go("/dashboard/candidates") },
      { id: "applications", label: "Applications Pipeline", group: "Navigate", hint: "Kanban board & stages", icon: KanbanSquare, action: go("/dashboard/applications") },
      { id: "resumes", label: "Resume Intelligence", group: "Navigate", hint: "Upload, parse & match evidence", icon: FileSearch, action: go("/dashboard/resumes") },
      { id: "interviews", label: "Interviews", group: "Navigate", hint: "Schedules, questions & feedback", icon: CalendarClock, action: go("/dashboard/interviews") },
      { id: "communications", label: "Communications", group: "Navigate", hint: "Drafts, approval & SMTP send", icon: Mail, action: go("/dashboard/communications") },
      { id: "onboarding", label: "Onboarding", group: "Navigate", hint: "Joining checklists & offers", icon: UserCheck, action: go("/dashboard/onboarding") },
      { id: "assistant", label: "AI Assistant", group: "Navigate", hint: "LangGraph agent & JD studio", icon: Sparkles, action: go("/dashboard/assistant") },
      { id: "analytics", label: "Analytics", group: "Navigate", hint: "Funnel, trends & audit log", icon: BarChart3, action: go("/dashboard/analytics") },
      { id: "team", label: "Team", group: "Workspace", hint: "Members, roles & invites", icon: UsersRound, action: go("/dashboard/team") },
      { id: "settings", label: "Settings", group: "Workspace", hint: "Org profile, Autopilot & SMTP", icon: Settings, action: go("/dashboard/settings") },
      { id: "guide", label: "How to Use Guide", group: "Workspace", hint: "HR handbook & AI rules", icon: BookOpen, action: go("/dashboard/how-to-use") },
      { id: "public-jobs", label: "Open Public Job Board", group: "Actions", hint: "/jobs", icon: Briefcase, action: go("/jobs") },
      {
        id: "toggle-theme",
        label: theme === "dark" ? "Switch to Light Theme" : "Switch to Dark Theme",
        group: "Appearance",
        hint: theme === "dark" ? "Soft Forest Light" : "Soft Forest Dark",
        icon: theme === "dark" ? Sun : Moon,
        action: () => {
          toggleTheme();
          onClose();
        },
      },
    ];
  }, [router, onClose, theme, toggleTheme]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items;
    return items.filter(
      (i) =>
        i.label.toLowerCase().includes(q) ||
        i.group.toLowerCase().includes(q) ||
        i.hint.toLowerCase().includes(q)
    );
  }, [items, query]);

  useEffect(() => {
    if (open) {
      setQuery("");
      setActiveIndex(0);
      setTimeout(() => inputRef.current?.focus(), 20);
    }
  }, [open]);

  useEffect(() => {
    setActiveIndex(0);
  }, [query]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      } else if (e.key === "ArrowDown") {
        e.preventDefault();
        setActiveIndex((idx) =>
          filtered.length ? (idx + 1) % filtered.length : 0
        );
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        setActiveIndex((idx) =>
          filtered.length ? (idx - 1 + filtered.length) % filtered.length : 0
        );
      } else if (e.key === "Enter" && filtered[activeIndex]) {
        e.preventDefault();
        filtered[activeIndex].action();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, filtered, activeIndex, onClose]);

  if (!open) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Command palette"
      className="fixed inset-0 z-50 flex items-start justify-center px-4 pt-[12vh]"
    >
      <div
        className="fixed inset-0 bg-evergreen/45 backdrop-blur-[3px]"
        onClick={onClose}
      />
      <div className="nm-popover relative z-10 w-full max-w-xl overflow-hidden rounded-panel">
        <div className="flex items-center gap-3 border-b border-border px-4 py-3.5">
          <Search className="h-4 w-4 shrink-0 text-ink-500" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Jump to a page or run a workspace action..."
            className="w-full bg-transparent text-sm text-ink-900 placeholder:text-ink-400 focus:outline-none"
          />
          <button
            type="button"
            onClick={onClose}
            aria-label="Close command palette"
            className="nm-raised-sm flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-ink-500 hover:text-ink-900"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        </div>

        <div className="scrollbar-none max-h-[340px] overflow-y-auto p-2">
          {filtered.length === 0 ? (
            <p className="px-4 py-8 text-center text-sm text-ink-500">
              No matching commands found.
            </p>
          ) : (
            filtered.map((item, idx) => {
              const Icon = item.icon;
              const active = idx === activeIndex;
              return (
                <button
                  key={item.id}
                  type="button"
                  onMouseEnter={() => setActiveIndex(idx)}
                  onClick={item.action}
                  className={cn(
                    "flex w-full items-center justify-between gap-3 rounded-btn px-3 py-2.5 text-left transition-colors",
                    active
                      ? "bg-soft-green text-forest dark:bg-hover-surface dark:text-ivory"
                      : "text-ink-800 hover:bg-hover-surface"
                  )}
                >
                  <span className="flex min-w-0 items-center gap-3">
                    <span
                      className={cn(
                        "flex h-8 w-8 shrink-0 items-center justify-center rounded-lg",
                        active
                          ? "bg-forest text-ivory dark:bg-brand-600 dark:text-evergreen"
                          : "nm-inset text-ink-600"
                      )}
                    >
                      <Icon className="h-4 w-4" />
                    </span>
                    <span className="min-w-0">
                      <span className="block truncate text-sm font-semibold">
                        {item.label}
                      </span>
                      <span className="block truncate text-[11px] text-ink-500">
                        {item.group} · {item.hint}
                      </span>
                    </span>
                  </span>
                  {active && <ArrowRight className="h-3.5 w-3.5 shrink-0" />}
                </button>
              );
            })
          )}
        </div>

        <div className="flex items-center justify-between border-t border-border bg-soft-surface px-4 py-2 text-[11px] text-ink-500">
          <span>Use ↑ ↓ to navigate · Enter to open · Esc to close</span>
          <span className="font-semibold text-ink-700">Ctrl / ⌘ + K</span>
        </div>
      </div>
    </div>
  );
}
