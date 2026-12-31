"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  BarChart3,
  Bell,
  BookOpen,
  Briefcase,
  CalendarClock,
  ChevronDown,
  ChevronRight,
  FileSearch,
  KanbanSquare,
  LayoutDashboard,
  LogOut,
  Mail,
  Menu,
  PanelLeftClose,
  PanelLeftOpen,
  Plus,
  Search,
  Settings,
  Sparkles,
  UserCheck,
  Users,
  UsersRound,
  X,
} from "lucide-react";

import { AmbientGlow } from "@/components/background/soft-forest-background";
import { ThemeToggle } from "@/components/theme/theme-provider";
import { BrandLogo } from "@/components/ui/brand-logo";
import { CommandPalette } from "@/components/ui/command-palette";
import { PageLoader } from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { apiRequest } from "@/lib/api";
import { cn, formatDate, formatLabel } from "@/lib/utils";
import type { ActivityLogItem, PaginatedResponse } from "@/types/api";

interface NavItem {
  href: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  section: "core" | "workspace";
}

const NAV_ITEMS: NavItem[] = [
  { href: "/dashboard", label: "Overview", icon: LayoutDashboard, section: "core" },
  { href: "/dashboard/jobs", label: "Jobs", icon: Briefcase, section: "core" },
  { href: "/dashboard/candidates", label: "Candidates", icon: Users, section: "core" },
  { href: "/dashboard/applications", label: "Applications", icon: KanbanSquare, section: "core" },
  { href: "/dashboard/resumes", label: "Resume Intelligence", icon: FileSearch, section: "core" },
  { href: "/dashboard/interviews", label: "Interviews", icon: CalendarClock, section: "core" },
  { href: "/dashboard/communications", label: "Communications", icon: Mail, section: "core" },
  { href: "/dashboard/onboarding", label: "Onboarding", icon: UserCheck, section: "core" },
  { href: "/dashboard/assistant", label: "AI Assistant", icon: Sparkles, section: "core" },
  { href: "/dashboard/analytics", label: "Analytics", icon: BarChart3, section: "core" },
  { href: "/dashboard/team", label: "Team", icon: UsersRound, section: "workspace" },
  { href: "/dashboard/settings", label: "Settings", icon: Settings, section: "workspace" },
  { href: "/dashboard/how-to-use", label: "How to use", icon: BookOpen, section: "workspace" },
];

const SIDEBAR_STORAGE_KEY = "smarthire_sidebar_collapsed";

export function AppShell({ children }: { children: React.ReactNode }) {
  const { context, loading, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  const [mobileOpen, setMobileOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [quickOpen, setQuickOpen] = useState(false);
  const [commandOpen, setCommandOpen] = useState(false);
  const [notifications, setNotifications] = useState<ActivityLogItem[]>([]);

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem(SIDEBAR_STORAGE_KEY);
      if (saved === "true") setSidebarCollapsed(true);
    } catch {
      // Ignore storage access errors in restricted browsers.
    }
  }, []);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCommandOpen((prev) => !prev);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  const toggleSidebar = () => {
    setSidebarCollapsed((prev) => {
      const next = !prev;
      try {
        window.localStorage.setItem(SIDEBAR_STORAGE_KEY, String(next));
      } catch {
        // Ignore storage access errors in restricted browsers.
      }
      return next;
    });
  };

  useEffect(() => {
    if (!loading && !context) {
      router.replace("/login");
    }
  }, [loading, context, router]);

  useEffect(() => {
    if (!notifOpen || !context) return;
    apiRequest<PaginatedResponse<ActivityLogItem>>("/audit/logs?page_size=5")
      .then((res) => setNotifications(res.items))
      .catch(() => setNotifications([]));
  }, [notifOpen, context]);

  if (loading || !context) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-soft-forest">
        <PageLoader label="Loading your SmartHire workspace..." />
      </div>
    );
  }

  // Logout MUST return users to the public landing page `/`
  const handleLogout = async () => {
    await logout();
    router.replace("/");
  };

  const initials = context.user.full_name
    .split(" ")
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() ?? "")
    .join("");

  const activeNav =
    NAV_ITEMS.find((item) =>
      item.href === "/dashboard"
        ? pathname === "/dashboard"
        : pathname.startsWith(item.href)
    ) ?? NAV_ITEMS[0];

  const closeMenus = () => {
    setNotifOpen(false);
    setProfileOpen(false);
    setQuickOpen(false);
  };

  const coreItems = NAV_ITEMS.filter((i) => i.section === "core");
  const workspaceItems = NAV_ITEMS.filter((i) => i.section === "workspace");

  const renderNavLink = (item: NavItem, collapsed: boolean) => {
    const Icon = item.icon;
    const active =
      item.href === "/dashboard"
        ? pathname === "/dashboard"
        : pathname.startsWith(item.href);

    return (
      <Link
        key={item.href}
        href={item.href}
        onClick={() => setMobileOpen(false)}
        title={collapsed ? item.label : undefined}
        aria-label={collapsed ? item.label : undefined}
        className={cn(
          "group flex items-center rounded-btn py-2.5 text-[13.5px] font-medium transition-all duration-150",
          collapsed ? "justify-center px-2" : "gap-2.5 px-3",
          active
            ? "bg-[#173B32] text-[#F5F1E8] shadow-[inset_2px_2px_5px_rgba(0,0,0,0.28),inset_-1px_-1px_3px_rgba(255,255,255,0.06)] ring-1 ring-inset ring-brass/40"
            : "text-[#B4C3B6] hover:bg-white/[0.06] hover:text-[#F5F1E8]"
        )}
      >
        <Icon
          className={cn(
            "h-[17px] w-[17px] shrink-0 transition-colors",
            active
              ? "text-[#B79A62]"
              : "text-[#8FA094] group-hover:text-[#F5F1E8]"
          )}
        />
        {!collapsed && <span className="truncate">{item.label}</span>}
      </Link>
    );
  };

  const renderSidebar = (collapsed: boolean) => (
    <div
      className="flex h-full flex-col text-[#F5F1E8]"
      style={{
        backgroundColor: "var(--ui-sidebar-bg)",
        boxShadow: "var(--ui-sidebar-shadow)",
      }}
    >
      <div
        className={cn(
          "flex h-16 shrink-0 items-center border-b border-white/[0.08]",
          collapsed ? "justify-center px-2" : "px-5"
        )}
      >
        <Link
          href="/dashboard"
          className="min-w-0"
          title={collapsed ? "SmartHire" : undefined}
        >
          <BrandLogo
            variant="dark"
            size="sm"
            iconOnly={collapsed}
            subtitle={collapsed ? undefined : context.organization.name}
          />
        </Link>
      </div>

      <nav
        aria-label="Workspace navigation"
        className={cn(
          "scrollbar-none min-h-0 flex-1 overflow-y-auto py-4",
          collapsed ? "space-y-1 px-2" : "space-y-5 px-3"
        )}
      >
        <div className="space-y-0.5">
          {!collapsed && (
            <p className="mb-1.5 px-3 text-[10px] font-semibold uppercase tracking-[0.14em] text-[#7E9083]">
              Recruitment
            </p>
          )}
          {coreItems.map((item) => renderNavLink(item, collapsed))}
        </div>

        <div className="space-y-0.5 border-t border-white/[0.07] pt-3">
          {!collapsed && (
            <p className="mb-1.5 px-3 text-[10px] font-semibold uppercase tracking-[0.14em] text-[#7E9083]">
              Workspace
            </p>
          )}
          {workspaceItems.map((item) => renderNavLink(item, collapsed))}
        </div>
      </nav>

      <div
        className={cn(
          "shrink-0 border-t border-white/[0.08]",
          collapsed ? "p-2.5" : "p-4"
        )}
      >
        {!collapsed && (
          <div className="mb-3 rounded-input bg-white/[0.05] px-3 py-2.5 ring-1 ring-inset ring-white/[0.06]">
            <div className="flex items-center justify-between gap-2">
              <p className="truncate text-xs font-semibold text-[#F5F1E8]">
                {context.organization.name}
              </p>
              <span className="shrink-0 rounded-full border border-[#B79A62]/45 bg-[#173B32] px-2 py-0.5 text-[10px] font-semibold text-[#F5F1E8]">
                {formatLabel(context.role)}
              </span>
            </div>
            <p className="mt-0.5 truncate text-[11px] text-[#A8B8A7]">
              {context.user.email}
            </p>
          </div>
        )}
        <button
          onClick={() => void handleLogout()}
          title={collapsed ? "Sign out" : undefined}
          aria-label="Sign out"
          className={cn(
            "flex w-full items-center justify-center rounded-btn border border-white/15 py-2 text-xs font-semibold text-[#F5F1E8]/90 transition-all duration-150 hover:bg-white/10 active:scale-[0.99]",
            collapsed ? "px-2" : "gap-2 px-3"
          )}
        >
          <LogOut className="h-3.5 w-3.5 shrink-0" />
          {!collapsed && <span>Sign out</span>}
        </button>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-soft-forest text-ink-900">
      {/* Desktop Deep Evergreen sidebar */}
      <aside
        className={cn(
          "hidden shrink-0 transition-[width] duration-200 ease-in-out lg:block",
          sidebarCollapsed ? "w-[72px]" : "w-[260px]"
        )}
      >
        <div className="sticky top-0 h-screen">
          {renderSidebar(sidebarCollapsed)}
        </div>
      </aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-evergreen/55 backdrop-blur-[2px]"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 w-[264px] shadow-2xl">
            <button
              aria-label="Close navigation"
              onClick={() => setMobileOpen(false)}
              className="absolute right-3 top-4 rounded-lg p-1.5 text-[#A8B8A7] hover:bg-white/10 hover:text-[#F5F1E8]"
            >
              <X className="h-5 w-5" />
            </button>
            {renderSidebar(false)}
          </aside>
        </div>
      )}

      {/* Main Soft Forest workspace with restrained ambient lighting (no floating shapes behind tables) */}
      <div className="relative flex min-w-0 flex-1 flex-col overflow-x-clip">
        <div
          aria-hidden="true"
          className="pointer-events-none fixed inset-0 z-0 overflow-hidden"
        >
          <AmbientGlow
            tone="ivory"
            className="absolute -right-[8%] -top-[14%] h-[420px] w-[520px] opacity-65"
          />
          <AmbientGlow
            tone="sage"
            className="absolute -bottom-[14%] left-[16%] h-[420px] w-[480px] opacity-45"
          />
        </div>
        <header className="sticky top-0 z-30 flex h-16 shrink-0 items-center justify-between gap-3 border-b border-border/80 bg-soft-forest/95 px-4 shadow-soft backdrop-blur-md lg:px-8">
          <div className="flex min-w-0 items-center gap-2.5">
            <button
              aria-label="Open navigation"
              onClick={() => setMobileOpen(true)}
              className="nm-raised-sm nm-pressed flex h-9 w-9 shrink-0 items-center justify-center rounded-btn text-ink-800 lg:hidden"
            >
              <Menu className="h-4 w-4" />
            </button>
            <button
              type="button"
              onClick={toggleSidebar}
              aria-label={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
              aria-expanded={!sidebarCollapsed}
              title={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
              className="nm-raised-sm nm-pressed hidden h-9 w-9 shrink-0 items-center justify-center rounded-btn text-ink-700 transition-colors hover:text-ink-900 lg:inline-flex"
            >
              {sidebarCollapsed ? (
                <PanelLeftOpen className="h-4 w-4" />
              ) : (
                <PanelLeftClose className="h-4 w-4" />
              )}
            </button>

            {/* Breadcrumbs */}
            <nav
              aria-label="Breadcrumb"
              className="flex min-w-0 items-center gap-1.5 text-sm"
            >
              <span className="hidden truncate text-ink-500 sm:inline">
                {context.organization.name}
              </span>
              <ChevronRight className="hidden h-3.5 w-3.5 shrink-0 text-ink-400 sm:inline" />
              <span className="truncate font-semibold text-ink-900">
                {activeNav.label}
              </span>
            </nav>
          </div>

          <div className="relative flex items-center gap-2">
            {/* Command Palette trigger (Ctrl/Cmd + K) */}
            <button
              type="button"
              onClick={() => setCommandOpen(true)}
              className="nm-inset hidden h-9 items-center gap-2 rounded-input px-3 text-xs text-ink-500 transition-colors hover:text-ink-800 md:inline-flex"
            >
              <Search className="h-3.5 w-3.5" />
              <span>Quick jump...</span>
              <kbd className="ml-2 rounded-md border border-border bg-soft-elevated px-1.5 py-0.5 text-[10px] font-semibold text-ink-600">
                ⌘K
              </kbd>
            </button>

            <ThemeToggle />

            {/* Quick Actions */}
            <div className="relative">
              <button
                type="button"
                aria-expanded={quickOpen}
                onClick={() => {
                  const next = !quickOpen;
                  closeMenus();
                  setQuickOpen(next);
                }}
                className="nm-raised-sm nm-pressed hidden h-9 items-center gap-1.5 rounded-btn px-3 text-xs font-semibold text-ink-900 transition-all hover:bg-hover-surface sm:inline-flex"
              >
                <Plus className="h-3.5 w-3.5 text-forest dark:text-sage" />
                Quick Action
              </button>
              {quickOpen && (
                <div className="nm-popover absolute right-0 mt-2.5 w-52 rounded-card p-1.5">
                  <Link
                    href="/dashboard/jobs"
                    onClick={closeMenus}
                    className="block rounded-btn px-3 py-2 text-xs font-medium text-ink-800 hover:bg-hover-surface"
                  >
                    Create Job Opening
                  </Link>
                  <Link
                    href="/dashboard/candidates"
                    onClick={closeMenus}
                    className="block rounded-btn px-3 py-2 text-xs font-medium text-ink-800 hover:bg-hover-surface"
                  >
                    Add Candidate
                  </Link>
                  <Link
                    href="/dashboard/resumes"
                    onClick={closeMenus}
                    className="block rounded-btn px-3 py-2 text-xs font-medium text-ink-800 hover:bg-hover-surface"
                  >
                    Upload Resumes
                  </Link>
                  <Link
                    href="/dashboard/team"
                    onClick={closeMenus}
                    className="block rounded-btn px-3 py-2 text-xs font-medium text-ink-800 hover:bg-hover-surface"
                  >
                    Invite Team Member
                  </Link>
                  <Link
                    href="/jobs"
                    onClick={closeMenus}
                    className="mt-1 block rounded-btn bg-soft-green px-3 py-2 text-xs font-semibold text-forest hover:bg-hover-surface dark:text-ivory"
                  >
                    Public Job Board →
                  </Link>
                </div>
              )}
            </div>

            {/* Notifications (real audit events) */}
            <div className="relative">
              <button
                type="button"
                aria-label="Workspace activity notifications"
                aria-expanded={notifOpen}
                onClick={() => {
                  const next = !notifOpen;
                  closeMenus();
                  setNotifOpen(next);
                }}
                className="nm-raised-sm nm-pressed flex h-9 w-9 items-center justify-center rounded-btn text-ink-800 hover:text-forest dark:hover:text-ivory"
              >
                <Bell className="h-4 w-4" />
              </button>
              {notifOpen && (
                <div className="nm-popover absolute right-0 mt-2.5 w-80 rounded-card p-3.5">
                  <p className="mb-2 text-xs font-semibold text-ink-900">
                    Recent Workspace Activity
                  </p>
                  {notifications.length === 0 ? (
                    <p className="py-4 text-center text-xs text-ink-500">
                      No recent activity events.
                    </p>
                  ) : (
                    <ul className="divide-y divide-border">
                      {notifications.map((n) => (
                        <li key={n.id} className="py-2.5">
                          <p className="text-xs font-semibold text-ink-900">
                            {formatLabel(n.action)}
                          </p>
                          <p className="mt-0.5 text-[11px] text-ink-500">
                            {formatLabel(n.entity_type)} ·{" "}
                            {formatDate(n.created_at)}
                          </p>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              )}
            </div>

            {/* User profile menu */}
            <div className="relative">
              <button
                type="button"
                aria-expanded={profileOpen}
                onClick={() => {
                  const next = !profileOpen;
                  closeMenus();
                  setProfileOpen(next);
                }}
                className="nm-raised-sm nm-pressed inline-flex h-9 items-center gap-2 rounded-btn px-2 text-left transition-all hover:bg-hover-surface"
              >
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-forest text-[10px] font-bold text-ivory dark:bg-brand-600 dark:text-evergreen">
                  {initials || "SH"}
                </span>
                <span className="hidden max-w-[116px] truncate text-xs font-semibold text-ink-900 sm:inline">
                  {context.user.full_name}
                </span>
                <ChevronDown className="h-3.5 w-3.5 text-ink-500" />
              </button>
              {profileOpen && (
                <div className="nm-popover absolute right-0 mt-2.5 w-56 rounded-card p-1.5">
                  <div className="border-b border-border px-3 py-2.5">
                    <p className="truncate text-xs font-semibold text-ink-900">
                      {context.user.full_name}
                    </p>
                    <p className="truncate text-[11px] text-ink-500">
                      {context.user.email}
                    </p>
                  </div>
                  <Link
                    href="/dashboard/settings"
                    onClick={closeMenus}
                    className="mt-1 block rounded-btn px-3 py-2 text-xs font-medium text-ink-800 hover:bg-hover-surface"
                  >
                    Workspace Settings
                  </Link>
                  <Link
                    href="/"
                    onClick={closeMenus}
                    className="block rounded-btn px-3 py-2 text-xs font-medium text-ink-800 hover:bg-hover-surface"
                  >
                    Public Home Page
                  </Link>
                  <button
                    type="button"
                    onClick={() => void handleLogout()}
                    className="mt-1 flex w-full items-center gap-2 rounded-btn px-3 py-2 text-xs font-semibold text-semantic-error hover:bg-semantic-error/10"
                  >
                    <LogOut className="h-3.5 w-3.5" />
                    Sign out
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        <main
          onClick={closeMenus}
          className="relative z-10 mx-auto w-full max-w-[1360px] flex-1 px-4 py-6 lg:px-8 lg:py-7"
        >
          {children}
        </main>

        <footer className="relative z-10 border-t border-border/80 bg-soft-forest/90 px-4 py-3.5 text-xs text-ink-500 lg:px-8">
          <div className="mx-auto flex max-w-[1360px] flex-col items-start justify-between gap-1 sm:flex-row sm:items-center">
            <p>
              SmartHire · Built by{" "}
              <a
                href="https://rohit-portfolio-delta-roan.vercel.app/"
                target="_blank"
                rel="noopener noreferrer"
                className="font-semibold text-forest underline decoration-brass underline-offset-2 transition-colors hover:text-evergreen dark:text-sage dark:hover:text-ivory"
              >
                Rohit Maurya
              </a>
            </p>
            <a
              href="https://rohit-portfolio-delta-roan.vercel.app/"
              target="_blank"
              rel="noopener noreferrer"
              className="text-ink-500 transition-colors hover:text-ink-900"
            >
              rohit-portfolio-delta-roan.vercel.app ↗
            </a>
          </div>
        </footer>
      </div>

      <CommandPalette
        open={commandOpen}
        onClose={() => setCommandOpen(false)}
      />
    </div>
  );
}
