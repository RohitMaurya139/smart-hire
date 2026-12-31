"use client";

import React, { useEffect } from "react";
import { Loader2, X } from "lucide-react";

import { cn } from "@/lib/utils";

/* ==========================================================================
   Buttons (12px radius, tactile hover & pressed Neumorphic states)
   ========================================================================== */

type ButtonVariant =
  | "primary"
  | "secondary"
  | "tertiary"
  | "ghost"
  | "icon"
  | "danger";
type ButtonSize = "sm" | "md" | "lg";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  loading?: boolean;
}

const variantClasses: Record<ButtonVariant, string> = {
  primary: "nm-brand-btn font-semibold",
  secondary:
    "nm-raised-sm nm-pressed text-ink-900 font-semibold hover:bg-hover-surface",
  tertiary:
    "bg-soft-green text-forest border border-border hover:bg-hover-surface font-semibold dark:text-ivory",
  ghost:
    "bg-transparent text-ink-800 font-medium hover:bg-hover-surface nm-pressed",
  icon: "nm-raised-sm nm-pressed text-ink-800 hover:text-forest dark:hover:text-ivory",
  danger:
    "bg-semantic-error text-white font-semibold shadow-raised-sm hover:opacity-95 active:translate-y-[1px]",
};

const sizeClasses: Record<ButtonSize, string> = {
  sm: "h-8 px-3 text-xs",
  md: "h-10 px-4 text-sm",
  lg: "h-11 px-6 text-sm",
};

export function Button({
  variant = "primary",
  size = "md",
  loading = false,
  disabled,
  className,
  children,
  ...props
}: ButtonProps) {
  return (
    <button
      disabled={disabled || loading}
      className={cn(
        "inline-flex items-center justify-center gap-2 rounded-btn transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring focus-visible:ring-offset-2 focus-visible:ring-offset-soft-forest disabled:cursor-not-allowed disabled:opacity-55",
        variant === "icon"
          ? size === "sm"
            ? "h-8 w-8 p-0"
            : size === "lg"
            ? "h-11 w-11 p-0"
            : "h-10 w-10 p-0"
          : sizeClasses[size],
        variantClasses[variant],
        className
      )}
      {...props}
    >
      {loading && <Loader2 className="h-4 w-4 animate-spin" />}
      {children}
    </button>
  );
}

/* ==========================================================================
   Inset Form Controls (14px radius, recessed Soft UI surface)
   ========================================================================== */

export function Input({
  className,
  ...props
}: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn(
        "nm-inset h-10 w-full rounded-input px-3.5 text-sm text-ink-900 placeholder:text-ink-400 transition-all duration-150 focus:border-focus-ring focus:outline-none focus:ring-2 focus:ring-focus-ring/25 disabled:cursor-not-allowed disabled:opacity-60",
        className
      )}
      {...props}
    />
  );
}

export function Select({
  className,
  ...props
}: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <select
      className={cn(
        "nm-inset h-10 w-full rounded-input px-3.5 text-sm text-ink-900 transition-all duration-150 focus:border-focus-ring focus:outline-none focus:ring-2 focus:ring-focus-ring/25 disabled:cursor-not-allowed disabled:opacity-60",
        className
      )}
      {...props}
    />
  );
}

export function Textarea({
  className,
  ...props
}: React.TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return (
    <textarea
      className={cn(
        "nm-inset w-full rounded-input px-3.5 py-2.5 text-sm text-ink-900 placeholder:text-ink-400 transition-all duration-150 focus:border-focus-ring focus:outline-none focus:ring-2 focus:ring-focus-ring/25 disabled:cursor-not-allowed disabled:opacity-60",
        className
      )}
      {...props}
    />
  );
}

/* ==========================================================================
   Cards (20px radius, balanced raised / inset / interactive hierarchy)
   ========================================================================== */

type CardVariant =
  | "default"
  | "elevated"
  | "inset"
  | "interactive"
  | "kpi"
  | "ai";

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: CardVariant;
}

const cardVariantClasses: Record<CardVariant, string> = {
  default: "nm-raised rounded-card",
  elevated: "nm-raised-lg rounded-panel",
  inset: "nm-inset rounded-card",
  interactive:
    "nm-raised rounded-card transition-all duration-200 hover:-translate-y-0.5 hover:shadow-raised-lg active:translate-y-0",
  kpi: "nm-raised rounded-card transition-all duration-200 hover:-translate-y-0.5 hover:shadow-raised-lg",
  ai: "nm-raised rounded-card border-l-[3px] border-l-brass",
};

export function Card({
  variant = "default",
  className,
  ...props
}: CardProps) {
  return (
    <div
      className={cn(
        "text-ink-900 transition-colors duration-200",
        cardVariantClasses[variant],
        className
      )}
      {...props}
    />
  );
}

/* ==========================================================================
   Badges & Status Indicators (Always paired with text — never color alone)
   ========================================================================== */

type BadgeTone = "neutral" | "blue" | "green" | "amber" | "red" | "purple";

const badgeTones: Record<BadgeTone, string> = {
  neutral:
    "bg-hover-surface text-ink-600 ring-border",
  blue:
    "bg-[#EAF0F6] text-[#355E84] ring-[#C9D8E8] dark:bg-[#376D9B]/20 dark:text-[#A4CEEF] dark:ring-[#376D9B]/35",
  green:
    "bg-[#EAF3EE] text-[#1F6A4B] ring-[#C6DFD1] dark:bg-[#27835D]/20 dark:text-[#86E0B8] dark:ring-[#27835D]/35",
  amber:
    "bg-[#FBF4E7] text-[#9A6A22] ring-[#ECD9B4] dark:bg-[#A96D20]/20 dark:text-[#F4CA81] dark:ring-[#A96D20]/35",
  red:
    "bg-[#FAECEB] text-[#A24440] ring-[#EBC8C6] dark:bg-[#B74747]/20 dark:text-[#F6A9A9] dark:ring-[#B74747]/35",
  purple:
    "bg-ivory text-forest ring-brass/45 dark:bg-brass/15 dark:text-[#E6CF9E] dark:ring-brass/35",
};

export function Badge({
  tone = "neutral",
  className,
  children,
}: {
  tone?: BadgeTone;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-semibold leading-tight ring-1 ring-inset",
        badgeTones[tone],
        className
      )}
    >
      {children}
    </span>
  );
}

export function statusBadgeTone(status: string): BadgeTone {
  switch (status) {
    case "published":
    case "selected":
    case "completed":
    case "approved":
    case "sent_sandbox":
    case "sent":
      return "green";
    case "shortlisted":
    case "interview":
    case "copied":
    case "scheduled":
    case "in_progress":
      return "blue";
    case "screening":
    case "paused":
    case "pending":
    case "rescheduled":
    case "deferred":
      return "amber";
    case "rejected":
    case "closed":
    case "cancelled":
    case "revoked":
    case "failed":
      return "red";
    case "withdrawn":
    case "archived":
    case "draft":
    default:
      return "neutral";
  }
}

/* ==========================================================================
   Empty State, Alert, Field, Loader, Skeleton
   ========================================================================== */

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="nm-inset flex flex-col items-center justify-center rounded-card px-6 py-12 text-center">
      <div className="nm-raised-sm mb-3.5 flex h-12 w-12 items-center justify-center rounded-icon text-forest dark:text-ivory">
        {icon}
      </div>
      <h3 className="text-sm font-semibold text-ink-900">{title}</h3>
      <p className="mt-1.5 max-w-sm text-sm text-ink-600">{description}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}

export function Alert({
  tone = "error",
  message,
  className,
}: {
  tone?: "error" | "success" | "info";
  message: string;
  className?: string;
}) {
  const styles = {
    error:
      "border-[#EBC8C6] bg-[#FAECEB] text-[#A24440] dark:border-[#B74747]/40 dark:bg-[#B74747]/15 dark:text-[#F6A9A9]",
    success:
      "border-[#C6DFD1] bg-[#EAF3EE] text-[#1F6A4B] dark:border-[#27835D]/40 dark:bg-[#27835D]/15 dark:text-[#86E0B8]",
    info:
      "border-[#C9D8E8] bg-[#EAF0F6] text-[#355E84] dark:border-[#376D9B]/40 dark:bg-[#376D9B]/15 dark:text-[#A4CEEF]",
  };
  return (
    <div
      role="alert"
      className={cn(
        "rounded-input border px-4 py-3 text-sm font-medium shadow-soft",
        styles[tone],
        className
      )}
    >
      {message}
    </div>
  );
}

export function Field({
  label,
  required,
  hint,
  error,
  children,
}: {
  label: string;
  required?: boolean;
  hint?: string;
  error?: string;
  children: React.ReactNode;
}) {
  return (
    <label className="block space-y-1.5">
      <span className="text-xs font-semibold text-ink-800">
        {label}
        {required && <span className="ml-0.5 text-semantic-error">*</span>}
      </span>
      {children}
      {error && (
        <span className="block text-xs font-medium text-semantic-error">
          {error}
        </span>
      )}
      {!error && hint && (
        <span className="block text-xs text-ink-500">{hint}</span>
      )}
    </label>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      aria-hidden="true"
      className={cn(
        "nm-inset animate-pulse rounded-input bg-hover-surface",
        className
      )}
    />
  );
}

export function PageLoader({ label = "Loading..." }: { label?: string }) {
  return (
    <div className="flex min-h-[260px] flex-col items-center justify-center gap-3 text-sm text-ink-600">
      <div className="nm-raised-sm flex h-11 w-11 items-center justify-center rounded-icon text-forest dark:text-ivory">
        <Loader2 className="h-5 w-5 animate-spin" />
      </div>
      <span className="font-medium">{label}</span>
    </div>
  );
}

/* ==========================================================================
   Accessible Soft UI Modal / Dialog (24px radius)
   ========================================================================== */

export function Dialog({
  open,
  onClose,
  title,
  description,
  children,
  maxWidth = "max-w-lg",
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  description?: string;
  children: React.ReactNode;
  maxWidth?: string;
}) {
  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={title}
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
    >
      <div
        className="fixed inset-0 bg-evergreen/45 backdrop-blur-[3px]"
        onClick={onClose}
      />
      <div
        className={cn(
          "nm-popover relative z-10 w-full rounded-panel p-6 transition-all duration-200",
          maxWidth
        )}
      >
        <div className="mb-4 flex items-start justify-between gap-4">
          <div>
            <h2 className="text-lg font-semibold text-ink-900">{title}</h2>
            {description && (
              <p className="mt-1 text-sm text-ink-600">{description}</p>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close dialog"
            className="nm-raised-sm nm-pressed flex h-8 w-8 shrink-0 items-center justify-center rounded-btn text-ink-600 hover:text-ink-900"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}

/* ==========================================================================
   Clean Enterprise Table Primitives (No heavy shadow per row)
   ========================================================================== */

export function DataTableContainer({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "nm-raised overflow-hidden rounded-card",
        className
      )}
    >
      <div className="overflow-x-auto">{children}</div>
    </div>
  );
}
