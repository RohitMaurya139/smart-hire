# Design System — SmartHire (Soft Forest Neumorphism)

> **Official Brand Name:** **SmartHire** (do NOT append "AI" to the brand name; AI is a product capability)
> **Official Tagline:** *Hire Smarter. Grow Faster.*
> **Visual Direction:** **Premium Soft UI + Neumorphism + Modern Enterprise SaaS** (Light & Dark Themes)
> **Source Tokens:** [`frontend/styles/design-tokens.css`](../frontend/styles/design-tokens.css) · [`frontend/tailwind.config.ts`](../frontend/tailwind.config.ts)
> **Maintained By:** [`./agents/UI_UX_AGENT.md`](./agents/UI_UX_AGENT.md)

---

## 1. Brand Identity & Logo System

- **Official Horizontal Raster Lockup (`frontend/public/logo/smarthire-primary.png`):** Displayed inside `.logo-plate` (`#F5F1E8`) on dark/navbar/auth surfaces to preserve crisp contrast in both themes.
- **Compact Vector Assets (`frontend/public/brand/`):** Geometric architectural **SH monogram** with restrained Antique Brass accent (`#B79A62`) used in the compact Deep Evergreen sidebar and favicon.
- **React Component:** `frontend/components/ui/brand-logo.tsx`.

## 2. Soft Forest Color Palette (Light & Dark Themes)

### Light Theme (Default)

| Token | Hex | Usage |
|---|---|---|
| Forest Green (`forest`) | `#173B32` | Primary brand actions, active indicators |
| Deep Evergreen (`evergreen`) | `#102B25` | Sidebar anchor, marketing footer, CTA card |
| Warm Ivory (`ivory`) | `#F5F1E8` | Inverse brand text, warm accent plate |
| Soft Forest Background (`soft-forest`) | `#EAEFE8` | Main application canvas & header |
| Light Sage (`light-sage`) | `#DCE5DA` | Secondary Soft UI surfaces |
| Sage Green (`sage`) | `#A8B8A7` | Secondary accent & dark-mode highlights |
| Antique Brass (`brass`) | `#B79A62` | Restrained premium accent (AI cards, step numbers) |
| Primary Text | `#172923` | Headings & primary copy |
| Secondary Text | `#52635A` | Body copy & metadata |
| Muted Text | `#68776E` | Helper text & placeholders |
| Border | `#D5DED4` | Hairline separators |
| Hover Surface | `#E3EAE1` | Hover background |
| Focus Ring | `#477E63` | Keyboard focus indicator |

### Dark Theme (`.dark` class persisted in `localStorage` as `smarthire_theme`)

| Token | Hex | Usage |
|---|---|---|
| Main Background | `#14251F` | Primary dark canvas |
| Secondary Background | `#192E26` | Alternate section band |
| Card Surface | `#20372E` | Standard raised card surface |
| Raised Surface | `#243C33` | Popovers, highlighted cards |
| Primary Text | `#EDF3EC` | Headings & body |
| Secondary Text | `#B4C4B8` | Supporting copy |
| Muted Text | `#879A8C` | Helper copy |
| Border | `#31483C` | Hairline separators |
| Brand Action | `#6D9C82` | Primary buttons & focus rings |

### Semantic Status Tokens *(always paired with text labels or icons)*

- Success: `#27835D` · Warning: `#A96D20` · Error: `#B74747` · Info: `#376D9B`

## 3. Dual-Direction Shadow System (Top-Left Light Source)

Centralized in `frontend/styles/design-tokens.css` and mapped as Tailwind `shadow-raised-sm`, `shadow-raised`, `shadow-raised-lg`, `shadow-inset`, `shadow-soft`, `shadow-pressed`, `shadow-popover`:

- `.nm-raised` — Standard cards & widgets (`20px` radius)
- `.nm-raised-lg` — Elevated hero preview, auth cards, detail panels (`24px` radius)
- `.nm-raised-sm` — Secondary buttons, icon buttons, Kanban cards, list items
- `.nm-inset` — Recessed inputs, selects, textareas, Kanban columns, segmented tab tracks, icon wells, progress tracks
- `.nm-pressed:active` — Tactile pressed state
- `.nm-brand-btn` — Forest Green (light) / Sage Green (dark) primary CTA button

## 4. Typography & Geometry

- **Font Family:** **Plus Jakarta Sans** (loaded non-blocking via Google Fonts `<link>` in `layout.tsx`, falling back gracefully to `Inter, system-ui, ...` for offline builds per `ADR-009`).
- **Radii:** Buttons `12px` (`rounded-btn`), Inputs `14px` (`rounded-input`), Cards `20px` (`rounded-card`), Panels & Modals `24px` (`rounded-panel`), Avatars `50%`.
- **Spacing:** 8-point system (`4px` base unit).

## 5. Key Shared Components & Patterns

- `frontend/components/background/soft-forest-background.tsx` — `SoftForestBackground` (`landing` | `auth` | `dashboard`), `AmbientGlow`, `FloatingSurface`, `InsetSurface`, `SoftArcAccent` (all strictly `aria-hidden` and `pointer-events-none`).
- `frontend/components/motion/motion-primitives.tsx` — `MotionRoot`, `FadeIn`, `HeadingReveal`, `ScrollReveal` / `RevealSection`, `StaggerContainer` / `StaggerGroup`, `StaggerItem`, `MotionCard`.
- `frontend/components/theme/theme-provider.tsx` — SSR-safe `ThemeProvider`, `useTheme()`, `ThemeToggle` (anti-flash inline script in `layout.tsx`).
- `frontend/components/ui/primitives.tsx` — `Button` (`primary|secondary|tertiary|ghost|icon|danger`), `Input`, `Select`, `Textarea`, `Card` (`default|elevated|inset|interactive|kpi|ai`), `Badge`, `EmptyState`, `Alert`, `Field`, `Skeleton`, `PageLoader`, `Dialog`, `DataTableContainer`.
- `frontend/components/ui/command-palette.tsx` — Keyboard-accessible **`Ctrl/Cmd + K`** quick navigation & theme toggle.
- `frontend/components/layout/app-shell.tsx` — Deep Evergreen collapsible sidebar, Soft Forest top bar with breadcrumbs, `⌘K` search pill, `ThemeToggle`, Quick Action menu, audit Notifications popover, Profile menu, mobile drawer, restrained ambient workspace lighting (no floating shapes behind tables/Kanban).
- **Layout Patterns:** Bento Dashboard (`/dashboard`), Master-Detail Split (`/dashboard/candidates`), Recessed-Column Kanban (`/dashboard/applications`), Split-Screen Workspaces (`/dashboard/resumes`, `/dashboard/onboarding`, `/dashboard/assistant` JD studio).

## 6. Motion & Accessibility

- `framer-motion` wrapped globally in `<MotionConfig reducedMotion="user">`.
- Slow GPU-only ambient CSS keyframes (`ambient-float-a`: 24s, `ambient-float-b`: 28s, `ambient-drift`: 34s) using `transform` & `opacity` only.
- Explicit `@media (prefers-reduced-motion: reduce)` rule in `design-tokens.css` disables ambient floating/drift animations and hover lift transforms.
- Visible `focus-visible` ring (`#6D9C82`); semantic badges always include text.
