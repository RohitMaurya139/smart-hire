import React from "react";

import { cn } from "@/lib/utils";

/**
 * SmartHire Brand Logo component.
 *
 * - `variant="lockup"`: Official horizontal transparent PNG lockup
 *   (`/logo/smarthire-primary.png`, 2207x758, aspect ratio preserved via `object-contain`).
 *   Best on light / Warm Ivory / White surfaces (navbar, auth, onboarding, public board).
 * - `variant="dark"` / `variant="light"`: Simplified vector SH monogram + wordmark for
 *   compact spaces (sidebar, mobile chrome) per `SmartHire-logo/README.md` guidance.
 */
export function BrandLogo({
  size = "md",
  variant = "light",
  subtitle,
  showTagline = false,
  iconOnly = false,
  className,
}: {
  size?: "sm" | "md" | "lg";
  variant?: "lockup" | "light" | "dark";
  subtitle?: string;
  showTagline?: boolean;
  iconOnly?: boolean;
  className?: string;
}) {
  if (variant === "lockup") {
    const heightClass =
      size === "sm"
        ? "h-9"
        : size === "lg"
        ? "h-12 sm:h-14"
        : "h-10 sm:h-11";
    return (
      <span className={cn("inline-flex items-center", className)}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src="/logo/smarthire-primary.png"
          alt="SmartHire — Hire Smarter. Grow Faster."
          width={2207}
          height={758}
          className={cn(heightClass, "w-auto max-w-full object-contain")}
        />
      </span>
    );
  }

  const isDark = variant === "dark";
  const iconSize = size === "sm" ? 26 : size === "lg" ? 36 : 30;
  const wordmarkClass =
    size === "sm"
      ? "text-[15px]"
      : size === "lg"
      ? "text-xl"
      : "text-[17px]";

  const primaryMarkFill = isDark ? "#F5F1E8" : "#173B32";
  const wordmarkColor = isDark ? "text-[#F5F1E8]" : "text-[#102B25]";
  const subColor = isDark ? "text-[#A8B8A7]" : "text-[#63716A]";

  return (
    <span className={cn("inline-flex items-center gap-2.5", className)}>
      <svg
        width={iconSize}
        height={iconSize}
        viewBox="0 0 64 64"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        className="shrink-0"
      >
        <path
          d="M12 18C12 13.5817 15.5817 10 20 10H36V18H21.5C20.6716 18 20 18.6716 20 19.5V26.5C20 27.3284 20.6716 28 21.5 28H34C38.4183 28 42 31.5817 42 36V46C42 50.4183 38.4183 54 34 54H12V46H32.5C33.3284 46 34 45.3284 34 44.5V37.5C34 36.6716 33.3284 36 32.5 36H20C15.5817 36 12 32.4183 12 28V18Z"
          fill={primaryMarkFill}
        />
        <rect x="46" y="10" width="8" height="44" rx="2" fill={primaryMarkFill} />
        <rect x="46" y="10" width="8" height="8" rx="2" fill="#B79A62" />
        <rect x="34" y="28" width="12" height="8" fill={primaryMarkFill} />
      </svg>
      {!iconOnly && (
        <span className="min-w-0 leading-none">
          <span
            className={cn(
              "block font-semibold tracking-[-0.025em]",
              wordmarkClass,
              wordmarkColor
            )}
          >
            SmartHire
          </span>
          {(subtitle || showTagline) && (
            <span
              className={cn(
                "mt-0.5 block truncate text-[11px] font-medium",
                subColor
              )}
            >
              {subtitle ?? "Hire Smarter. Grow Faster."}
            </span>
          )}
        </span>
      )}
    </span>
  );
}
