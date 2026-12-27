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
  FileSearch,
  KanbanSquare,
  LayoutDashboard,
  LogOut,
  Mail,
  Menu,
  PanelLeftClose,
  PanelLeftOpen,
  Plus,
  Settings,
  Sparkles,
  UserCheck,
  Users,
  UsersRound,
  X,
} from "lucide-react";

import { BrandLogo } from "@/components/ui/brand-logo";
import { PageLoader } from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { apiRequest } from "@/lib/api";
import { cn, formatDate, formatLabel } from "@/lib/utils";
import type { ActivityLogItem, PaginatedResponse } from "@/types/api";

interface NavItem {
  href: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
}

const NAV_ITEMS: NavItem[] = [
  { href: "/dashboard", label: "Overview", icon: LayoutDashboard },
  { href: "/dashboard/jobs", label: "Jobs", icon: Briefcase },
  { href: "/dashboard/candidates", label: "Candidates", icon: Users },
  { href: "/dashboard/applications", label: "Applications", icon: KanbanSquare },
  {
    href: "/dashboard/resumes",
    label: "Resume Intelligence",
    icon: FileSearch,
  },
  {
    href: "/dashboard/interviews",
    label: "Interviews",
    icon: CalendarClock,
  },
  {
    href: "/dashboard/communications",
    label: "Communications",
    icon: Mail,
  },
  {
    href: "/dashboard/onboarding",
    label: "Onboarding",
    icon: UserCheck,
  },
  {
    href: "/dashboard/assistant",
    label: "AI Assistant",
    icon: Sparkles,
  },
  { href: "/dashboard/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/dashboard/team", label: "Team", icon: UsersRound },
  { href: "/dashboard/settings", label: "Settings", icon: Settings },
  { href: "/dashboard/how-to-use", label: "How to use", icon: BookOpen },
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
  const [notifications, setNotifications] = useState<ActivityLogItem[]>([]);

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem(SIDEBAR_STORAGE_KEY);
      if (saved === "true") setSidebarCollapsed(true);
    } catch {
      // Ignore storage access errors in restricted browsers.
    }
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
    return <PageLoader label="Loading your SmartHire workspace..." />;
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

  const closeMenus = () => {
    setNotifOpen(false);
    setProfileOpen(false);
    setQuickOpen(false);
  };

  // Deep Evergreen (#102B25) sidebar with Forest Green (#173B32) active surface
  const renderSidebar = (collapsed: boolean) => (
    <div className="flex h-full flex-col bg-[#102B25] text-[#F5F1E8]">
      <div
        className={cn(
          "flex h-16 shrink-0 items-center border-b border-white/10",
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
          "scrollbar-none min-h-0 flex-1 space-y-0.5 overflow-y-auto py-4",
          collapsed ? "px-2" : "px-3"
        )}
      >
        {NAV_ITEMS.map((item) => {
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
                "flex items-center rounded-lg py-2 text-sm font-medium transition-colors",
                collapsed ? "justify-center px-2" : "justify-between px-3",
                active
                  ? "bg-[#173B32] text-[#F5F1E8] ring-1 ring-inset ring-[#B79A62]/35"
                  : "text-[#A8B8A7] hover:bg-white/5 hover:text-[#F5F1E8]"
              )}
            >
              <span
                className={cn(
                  "flex items-center",
                  collapsed ? "justify-center" : "gap-2.5"
                )}
              >
                <Icon
                  className={cn(
                    "h-4 w-4 shrink-0",
                    active ? "text-[#B79A62]" : "text-[#89948D]"
                  )}
                />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </span>
            </Link>
          );
        })}
      </nav>

      <div
        className={cn(
          "shrink-0 border-t border-white/10",
          collapsed ? "p-2.5" : "p-4"
        )}
      >
        {!collapsed && (
          <div className="mb-3 flex items-center justify-between gap-2">
            <div className="min-w-0">
              <p className="truncate text-xs font-semibold text-[#F5F1E8]">
                {context.organization.name}
              </p>
              <p className="text-[11px] text-[#A8B8A7]">
                {formatLabel(context.role)}
              </p>
            </div>
            <span className="shrink-0 rounded-full border border-[#B79A62]/40 bg-[#173B32] px-2 py-0.5 text-[10px] font-medium text-[#F5F1E8]">
              {formatLabel(context.role)}
            </span>
          </div>
        )}
        <button
          onClick={() => void handleLogout()}
          title={collapsed ? "Sign out" : undefined}
          aria-label="Sign out"
          className={cn(
            "flex w-full items-center justify-center rounded-lg border border-white/15 py-1.5 text-xs font-medium text-[#F5F1E8]/90 transition-colors hover:bg-white/10",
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
    <div className="flex min-h-screen bg-[#F5F1E8]">
      {/* Desktop Deep Evergreen sidebar */}
      <aside
        className={cn(
          "hidden shrink-0 transition-[width] duration-200 ease-in-out lg:block",
          sidebarCollapsed ? "w-[68px]" : "w-64"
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
            className="fixed inset-0 bg-[#102B25]/55 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 w-64 shadow-2xl">
            <button
              aria-label="Close navigation"
              onClick={() => setMobileOpen(false)}
              className="absolute right-3 top-4 rounded-lg p-1 text-[#A8B8A7] hover:bg-white/10"
            >
              <X className="h-5 w-5" />
            </button>
            {renderSidebar(false)}
          </aside>
        </div>
      )}

      {/* Main Warm Ivory workspace */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-16 shrink-0 items-center justify-between border-b border-[#E1E6DF] bg-white px-4 shadow-sm lg:px-8">
          <div className="flex items-center gap-3">
            <button
              aria-label="Open navigation"
              onClick={() => setMobileOpen(true)}
              className="rounded-lg p-2 text-[#172923] hover:bg-[#EDF2EC] lg:hidden"
            >
              <Menu className="h-5 w-5" />
            </button>
            <button
              type="button"
              onClick={toggleSidebar}
              aria-label={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
              aria-expanded={!sidebarCollapsed}
              title={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
              className="hidden rounded-lg p-1.5 text-[#63716A] transition-colors hover:bg-[#EDF2EC] hover:text-[#172923] lg:inline-flex"
            >
              {sidebarCollapsed ? (
                <PanelLeftOpen className="h-4 w-4" />
              ) : (
                <PanelLeftClose className="h-4 w-4" />
              )}
            </button>
            <div className="text-sm text-[#63716A]">
              Workspace:{" "}
              <span className="font-semibold text-[#172923]">
                {context.organization.name}
              </span>
            </div>
          </div>

          <div className="relative flex items-center gap-2">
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
                className="hidden items-center gap-1.5 rounded-lg border border-[#E1E6DF] bg-white px-3 py-1.5 text-xs font-medium text-[#172923] hover:bg-[#EDF2EC] sm:inline-flex"
              >
                <Plus className="h-3.5 w-3.5 text-[#173B32]" />
                Quick Action
              </button>
              {quickOpen && (
                <div className="absolute right-0 mt-2 w-48 rounded-xl border border-[#E1E6DF] bg-white p-1.5 shadow-lg">
                  <Link
                    href="/dashboard/jobs"
                    onClick={closeMenus}
                    className="block rounded-lg px-3 py-2 text-xs font-medium text-[#172923] hover:bg-[#EDF2EC]"
                  >
                    Create Job Opening
                  </Link>
                  <Link
                    href="/dashboard/candidates"
                    onClick={closeMenus}
                    className="block rounded-lg px-3 py-2 text-xs font-medium text-[#172923] hover:bg-[#EDF2EC]"
                  >
                    Add Candidate
                  </Link>
                  <Link
                    href="/dashboard/team"
                    onClick={closeMenus}
                    className="block rounded-lg px-3 py-2 text-xs font-medium text-[#172923] hover:bg-[#EDF2EC]"
                  >
                    Invite Team Member
                  </Link>
                  <Link
                    href="/jobs"
                    onClick={closeMenus}
                    className="block rounded-lg px-3 py-2 text-xs font-medium text-[#173B32] hover:bg-[#EAF0E9]"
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
                className="rounded-lg p-2 text-[#172923] hover:bg-[#EDF2EC]"
              >
                <Bell className="h-4 w-4" />
              </button>
              {notifOpen && (
                <div className="absolute right-0 mt-2 w-72 rounded-xl border border-[#E1E6DF] bg-white p-3 shadow-lg">
                  <p className="mb-2 text-xs font-semibold text-[#172923]">
                    Recent Workspace Activity
                  </p>
                  {notifications.length === 0 ? (
                    <p className="py-3 text-xs text-[#63716A]">
                      No recent activity events.
                    </p>
                  ) : (
                    <ul className="divide-y divide-[#E1E6DF]">
                      {notifications.map((n) => (
                        <li key={n.id} className="py-2">
                          <p className="text-xs font-medium text-[#172923]">
                            {formatLabel(n.action)}
                          </p>
                          <p className="text-[11px] text-[#63716A]">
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
                className="inline-flex items-center gap-2 rounded-lg border border-[#E1E6DF] bg-white px-2 py-1 text-left transition-colors hover:bg-[#EDF2EC]"
              >
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-[#173B32] text-[10px] font-semibold text-[#F5F1E8]">
                  {initials || "SH"}
                </span>
                <span className="hidden max-w-[120px] truncate text-xs font-medium text-[#172923] sm:inline">
                  {context.user.full_name}
                </span>
                <ChevronDown className="h-3.5 w-3.5 text-[#89948D]" />
              </button>
              {profileOpen && (
                <div className="absolute right-0 mt-2 w-56 rounded-xl border border-[#E1E6DF] bg-white p-1.5 shadow-lg">
                  <div className="border-b border-[#E1E6DF] px-3 py-2">
                    <p className="truncate text-xs font-semibold text-[#172923]">
                      {context.user.full_name}
                    </p>
                    <p className="truncate text-[11px] text-[#63716A]">
                      {context.user.email}
                    </p>
                  </div>
                  <Link
                    href="/dashboard/settings"
                    onClick={closeMenus}
                    className="mt-1 block rounded-lg px-3 py-2 text-xs font-medium text-[#172923] hover:bg-[#EDF2EC]"
                  >
                    Workspace Settings
                  </Link>
                  <Link
                    href="/"
                    onClick={closeMenus}
                    className="block rounded-lg px-3 py-2 text-xs font-medium text-[#172923] hover:bg-[#EDF2EC]"
                  >
                    Public Home Page
                  </Link>
                  <button
                    type="button"
                    onClick={() => void handleLogout()}
                    className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium text-[#C75A55] hover:bg-[#FAECEB]"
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
          className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 lg:px-8"
        >
          {children}
        </main>

        <footer className="border-t border-[#E1E6DF] bg-[#F5F1E8] px-4 py-3 text-xs text-[#63716A] lg:px-8">
          <div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-1 sm:flex-row sm:items-center">
            <p>
              SmartHire · Built by{" "}
              <a
                href="https://rm-portfolio-zeta.vercel.app/"
                target="_blank"
                rel="noopener noreferrer"
                className="font-medium text-[#173B32] underline decoration-[#B79A62] underline-offset-2 transition-colors hover:text-[#102B25]"
              >
                Rohit Maurya
              </a>
            </p>
            <a
              href="https://rm-portfolio-zeta.vercel.app/"
              target="_blank"
              rel="noopener noreferrer"
              className="text-[#63716A] transition-colors hover:text-[#173B32]"
            >
              rm-portfolio-zeta.vercel.app ↗
            </a>
          </div>
        </footer>
      </div>
    </div>
  );
}
