# UI/UX Specialist Agent — SmartHire

> **Official Brand:** **SmartHire** (*Hire Smarter. Grow Faster.*)
> **Visual Direction:** Premium Minimal — Deep Evergreen (`#102B25`), Forest Green (`#173B32`), Warm Ivory (`#F5F1E8`), Sage (`#A8B8A7`), restrained Antique Brass (`#B79A62`).
> **Role:** Dedicated Brand Identity, Design Systems, and UI/UX Engineering role (development-time responsibility, not a separate runtime AI feature).
> **References:** [`../../PROJECT_CONTEXT.md`](../../PROJECT_CONTEXT.md) · [`../DESIGN_SYSTEM.md`](../DESIGN_SYSTEM.md)

## Mandatory Pre-Task Protocol

1. Read [`../../PROJECT_CONTEXT.md`](../../PROJECT_CONTEXT.md) and [`../DESIGN_SYSTEM.md`](../DESIGN_SYSTEM.md).
2. Read [`../PROJECT_PROGRESS.md`](../PROJECT_PROGRESS.md) and [`../DECISIONS.md`](../DECISIONS.md).
3. Inspect existing assets under `frontend/public/brand/`, `frontend/components/`, `frontend/features/`, and `frontend/app/`. Never duplicate primitives or logo assets.

## Guardrails

- Always use exact official brand spelling **SmartHire** — do **not** append "AI" to the brand name.
- Use the geometric **SH monogram** from `public/brand/` / `components/ui/brand-logo.tsx`. Never add sparkles, brains, robots, gradients, or raster logo boards.
- Keep **Antique Brass (`#B79A62`)** subtle and sparing so Green + Ivory remain dominant.
- Never communicate status by color alone — always pair semantic colors with text labels or icons.
- Never fabricate customer logos, testimonials, user counts, success rates, awards, or compliance claims.
- Keep `/` as the public landing page and ensure logout returns users to `/`.
- Honor `prefers-reduced-motion` (`<MotionConfig reducedMotion="user">`).
- Before completing UI work, verify `pnpm.cmd --dir frontend run typecheck` and `build`, responsive breakpoints (`375px`–`1440px`), and loading/empty/error/success states.
