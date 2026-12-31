import React from "react";

import { cn } from "@/lib/utils";

/**
 * Reusable Ambient Radial Glow (pure CSS gradient — zero full-screen blur filters).
 * Strictly decorative: aria-hidden and pointer-events-none.
 */
export function AmbientGlow({
  tone = "sage",
  className,
  drift = false,
}: {
  tone?: "sage" | "ivory" | "soft" | "brass" | "forest";
  className?: string;
  drift?: boolean;
}) {
  const colorMap: Record<NonNullable<typeof tone>, string> = {
    sage: "var(--ambient-sage)",
    ivory: "var(--ambient-ivory)",
    soft: "var(--ambient-soft)",
    brass: "var(--ambient-brass)",
    forest: "var(--ambient-forest)",
  };

  return (
    <div
      aria-hidden="true"
      className={cn(
        "pointer-events-none select-none rounded-full",
        drift && "animate-ambient-drift",
        className
      )}
      style={{
        background: `radial-gradient(circle, ${colorMap[tone]} 0%, transparent 70%)`,
      }}
    />
  );
}

/**
 * Soft Raised Floating Shape (Neumorphic decorative rounded surface).
 * Slow GPU-only transform float; automatically simplified on mobile and disabled
 * when prefers-reduced-motion is active.
 */
export function FloatingSurface({
  variant = "sage",
  animation = "a",
  className,
  delaySeconds = 0,
}: {
  variant?: "sage" | "ivory";
  animation?: "a" | "b" | "none";
  className?: string;
  delaySeconds?: number;
}) {
  return (
    <div
      aria-hidden="true"
      className={cn(
        "pointer-events-none select-none",
        variant === "ivory" ? "nm-floating-shape-ivory" : "nm-floating-shape",
        animation === "a" && "animate-ambient-a",
        animation === "b" && "animate-ambient-b",
        className
      )}
      style={delaySeconds ? { animationDelay: `${delaySeconds}s` } : undefined}
    />
  );
}

/**
 * Recessed Neumorphic Background Surface for framing section content.
 */
export function InsetSurface({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={cn("nm-inset rounded-[32px]", className)}>{children}</div>
  );
}

/**
 * Subtle Architectural Geometric Arc SVG (restrained decorative linework).
 */
export function SoftArcAccent({ className }: { className?: string }) {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 600 220"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={cn("pointer-events-none select-none", className)}
    >
      <path
        d="M-40 200 C120 20, 440 20, 640 190"
        stroke="currentColor"
        strokeWidth="1"
        strokeOpacity="0.14"
      />
      <path
        d="M20 215 C180 65, 420 65, 580 205"
        stroke="currentColor"
        strokeWidth="1"
        strokeOpacity="0.08"
        strokeDasharray="4 6"
      />
    </svg>
  );
}

/**
 * Unified Layered Soft Forest Background Container.
 *
 * - `variant="landing"`: Expressive ambient radial lighting + soft floating
 *   rounded shapes (hidden/simplified on mobile to preserve performance).
 * - `variant="auth"`: Calm ambient glow framing centered auth/onboarding cards.
 * - `variant="dashboard"`: Ultra-restrained pale sage base + minimal radial
 *   lighting (ZERO floating shapes behind tables, forms, or Kanban columns).
 */
export function SoftForestBackground({
  variant = "landing",
  className,
  children,
}: {
  variant?: "landing" | "auth" | "dashboard";
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <div
      className={cn(
        "relative min-h-screen overflow-x-clip bg-soft-forest text-ink-900",
        className
      )}
    >
      {/* Fixed/Absolute Non-Interactive Decorative Layers (behind all content) */}
      <div
        aria-hidden="true"
        className="pointer-events-none fixed inset-0 z-0 overflow-hidden"
      >
        {variant === "landing" && (
          <>
            <AmbientGlow
              tone="sage"
              drift
              className="absolute -left-[12%] -top-[10%] h-[520px] w-[520px] sm:h-[680px] sm:w-[680px]"
            />
            <AmbientGlow
              tone="ivory"
              className="absolute -right-[10%] top-[6%] h-[440px] w-[440px] sm:h-[620px] sm:w-[620px]"
            />
            <AmbientGlow
              tone="soft"
              className="absolute bottom-[-12%] left-[22%] hidden h-[520px] w-[720px] md:block"
            />
            <AmbientGlow
              tone="brass"
              className="absolute right-[18%] top-[44%] hidden h-[340px] w-[340px] lg:block"
            />
          </>
        )}

        {variant === "auth" && (
          <>
            <AmbientGlow
              tone="sage"
              drift
              className="absolute -left-[14%] -top-[14%] h-[460px] w-[460px]"
            />
            <AmbientGlow
              tone="ivory"
              className="absolute -bottom-[16%] -right-[10%] h-[480px] w-[480px]"
            />
            <FloatingSurface
              variant="ivory"
              animation="a"
              className="absolute -right-24 top-20 hidden h-56 w-56 rounded-[56px] rotate-12 md:block"
            />
            <FloatingSurface
              variant="sage"
              animation="b"
              delaySeconds={-6}
              className="absolute -left-20 bottom-16 hidden h-48 w-48 rounded-[48px] -rotate-12 md:block"
            />
          </>
        )}

        {variant === "dashboard" && (
          <>
            <AmbientGlow
              tone="ivory"
              className="absolute -right-[10%] -top-[12%] h-[420px] w-[520px] opacity-70"
            />
            <AmbientGlow
              tone="sage"
              className="absolute -bottom-[14%] left-[12%] h-[420px] w-[480px] opacity-55"
            />
          </>
        )}
      </div>

      {/* Actual Content Layer (always strictly above background) */}
      <div className="relative z-10">{children}</div>
    </div>
  );
}
