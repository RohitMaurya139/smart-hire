import React from "react";
import { Loader2 } from "lucide-react";

import { cn } from "@/lib/utils";

type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";
type ButtonSize = "sm" | "md" | "lg";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  loading?: boolean;
}

const variantClasses: Record<ButtonVariant, string> = {
  primary:
    "bg-[#173B32] text-[#F5F1E8] hover:bg-[#102B25] focus-visible:ring-[#6D9C82] shadow-sm",
  secondary:
    "bg-white text-[#172923] border border-[#E1E6DF] hover:bg-[#EDF2EC] focus-visible:ring-[#6D9C82]",
  ghost: "text-[#172923] hover:bg-[#EDF2EC] focus-visible:ring-[#6D9C82]",
  danger:
    "bg-[#C75A55] text-white hover:bg-[#A94944] focus-visible:ring-[#C75A55] shadow-sm",
};

const sizeClasses: Record<ButtonSize, string> = {
  sm: "h-8 px-3 text-xs",
  md: "h-9 px-4 text-sm",
  lg: "h-11 px-5 text-sm",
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
        "inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-1 disabled:cursor-not-allowed disabled:opacity-60",
        variantClasses[variant],
        sizeClasses[size],
        className
      )}
      {...props}
    >
      {loading && <Loader2 className="h-4 w-4 animate-spin" />}
      {children}
    </button>
  );
}

export function Input({
  className,
  ...props
}: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn(
        "h-9 w-full rounded-lg border border-[#E1E6DF] bg-white px-3 text-sm text-[#172923] placeholder:text-[#89948D] focus:border-[#6D9C82] focus:outline-none focus:ring-2 focus:ring-[#6D9C82]/25 disabled:bg-[#EDF2EC]",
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
        "h-9 w-full rounded-lg border border-[#E1E6DF] bg-white px-3 text-sm text-[#172923] focus:border-[#6D9C82] focus:outline-none focus:ring-2 focus:ring-[#6D9C82]/25 disabled:bg-[#EDF2EC]",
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
        "w-full rounded-lg border border-[#E1E6DF] bg-white px-3 py-2 text-sm text-[#172923] placeholder:text-[#89948D] focus:border-[#6D9C82] focus:outline-none focus:ring-2 focus:ring-[#6D9C82]/25",
        className
      )}
      {...props}
    />
  );
}

export function Card({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-xl border border-[#E1E6DF] bg-white shadow-sm",
        className
      )}
      {...props}
    />
  );
}

type BadgeTone = "neutral" | "blue" | "green" | "amber" | "red" | "purple";

// Uses exact SmartHire semantic colors paired with text labels (never color alone)
const badgeTones: Record<BadgeTone, string> = {
  neutral: "bg-[#EDF2EC] text-[#63716A] ring-[#E1E6DF]",
  blue: "bg-[#EAF0F6] text-[#355E84] ring-[#C9D8E8]",
  green: "bg-[#EAF3EE] text-[#1F6A4B] ring-[#C6DFD1]",
  amber: "bg-[#FBF4E7] text-[#9A6A22] ring-[#ECD9B4]",
  red: "bg-[#FAECEB] text-[#A24440] ring-[#EBC8C6]",
  purple: "bg-[#F5F1E8] text-[#173B32] ring-[#B79A62]/40",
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
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset",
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
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-[#CED5CC] bg-white px-6 py-12 text-center">
      <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-full bg-[#EAF0E9] text-[#173B32]">
        {icon}
      </div>
      <h3 className="text-sm font-semibold text-[#172923]">{title}</h3>
      <p className="mt-1 max-w-sm text-sm text-[#63716A]">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function Alert({
  tone = "error",
  message,
}: {
  tone?: "error" | "success" | "info";
  message: string;
}) {
  const styles = {
    error: "border-[#EBC8C6] bg-[#FAECEB] text-[#A24440]",
    success: "border-[#C6DFD1] bg-[#EAF3EE] text-[#1F6A4B]",
    info: "border-[#C9D8E8] bg-[#EAF0F6] text-[#355E84]",
  };
  return (
    <div
      role="alert"
      className={cn(
        "rounded-lg border px-3.5 py-2.5 text-sm font-medium",
        styles[tone]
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
  children,
}: {
  label: string;
  required?: boolean;
  hint?: string;
  children: React.ReactNode;
}) {
  return (
    <label className="block space-y-1.5">
      <span className="text-xs font-medium text-[#172923]">
        {label}
        {required && <span className="ml-0.5 text-[#C75A55]">*</span>}
      </span>
      {children}
      {hint && <span className="block text-xs text-[#63716A]">{hint}</span>}
    </label>
  );
}

export function PageLoader({ label = "Loading..." }: { label?: string }) {
  return (
    <div className="flex min-h-[240px] items-center justify-center gap-2 text-sm text-[#63716A]">
      <Loader2 className="h-4 w-4 animate-spin text-[#173B32]" />
      <span>{label}</span>
    </div>
  );
}
