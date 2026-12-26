# Design System — SmartHire

> **Official Brand Name:** **SmartHire** (do NOT append "AI" to the brand name; AI is a product capability)
> **Official Tagline:** *Hire Smarter. Grow Faster.*
> **Visual Direction:** Premium Minimal — Dark Forest Green + Deep Evergreen + Warm Ivory
> **Maintained By:** [`./agents/UI_UX_AGENT.md`](./agents/UI_UX_AGENT.md)

---

## 1. Brand Identity & Logo System (`frontend/public/brand/`)

- **Primary Concept:** Architectural geometric **SH monogram** combining **S** (Smart, strategy) and **H** (Hiring, human talent), accented sparingly with **Antique Brass (`#B79A62`)** symbolizing achievement, quality, and upward progress.
- **No clichés:** Never use AI sparkles, robot heads, brains, stock icons, gradients, or heavy shadows inside the logo.
- **Official Horizontal Raster Lockup (`frontend/public/logo/smarthire-primary.png`):**
  - Source: `SmartHire-logo/smarthire-primary.png` (`2207 × 758`, transparent ARGB PNG, aspect ratio `2.912:1`).
  - Use on primary light/Warm Ivory/White surfaces via `<BrandLogo variant="lockup" />` with `object-contain` (never distort, crop, or shrink into small sidebars/favicons).
  - On dark Deep Evergreen footer, display inside a crisp Warm Ivory plate (`bg-[#F5F1E8] rounded-xl px-3.5 py-2`) so dark wordmark contrast stays sharp.
  - Note from `SmartHire-logo/README.md`: for future production crispness at every scale, trace/recreate the approved raster mark as editable vector SVG paths.
- **Compact Vector Assets (`frontend/public/brand/`):**
  - `smarthire-logo.svg` — Primary horizontal logo (SH mark + `SmartHire` + tagline)
  - `smarthire-logo-light.svg` — Forest Green mark & wordmark on Warm Ivory / light backgrounds
  - `smarthire-logo-dark.svg` — Warm Ivory mark & wordmark on Deep Evergreen / dark backgrounds
  - `smarthire-logo-mono.svg` — Monochrome single-color logo for print & documents
  - `smarthire-symbol.svg` — Standalone SH symbol
  - `smarthire-icon.svg` — App icon (SH centered inside Deep Evergreen rounded square)
  - `smarthire-favicon.svg` — Simplified SH mark legible at 16px / 32px
- **React Component:** `frontend/components/ui/brand-logo.tsx` (`variant="light" | "dark"`, `size="sm" | "md" | "lg"`, optional `subtitle` or `showTagline`).

## 2. Official Color Palette

### Core Brand Tokens

| Token | Hex | Usage |
|---|---|---|
| Forest Green (`forest`) | `#173B32` | Primary buttons, active navigation, brand actions |
| Deep Evergreen (`evergreen`) | `#102B25` | Sidebar, hero backdrop, footer, high-contrast surfaces |
| Warm Ivory (`ivory`) | `#F5F1E8` | Main site canvas, workspace background, light bands |
| Sage Green (`sage`) | `#A8B8A7` | Secondary accents, muted UI surfaces, supporting charts |
| Antique Brass (`brass`) | `#B79A62` | Sparing logo accents, selected highlights (never dominant) |

### Extended Interface Tokens

| Token | Hex | Usage |
|---|---|---|
| Primary text | `#172923` | Headings, active labels, high-contrast copy |
| Secondary text | `#63716A` | Body copy, supporting metadata |
| Muted text | `#89948D` | Captions, placeholders, subtle icons |
| White surface | `#FFFFFF` | Cards, tables, forms, modals, top bar |
| Soft green surface | `#EAF0E9` | Highlighted panels, active tints, solution cards |
| Border | `#E1E6DF` | Hairline borders, row dividers |
| Hover surface | `#EDF2EC` | Hover states on inputs, buttons, table rows |
| Focus ring | `#6D9C82` | Keyboard focus ring |

### Semantic Status Tokens *(never communicate status by color alone — always pair with text label or icon)*

| Meaning | Hex | Paired Pill Background / Text |
|---|---|---|
| Success | `#27835D` | `#EAF3EE` / `#1F6A4B` |
| Warning | `#C58A36` | `#FBF4E7` / `#9A6A22` |
| Error | `#C75A55` | `#FAECEB` / `#A24440` |
| Information | `#4779A8` | `#EAF0F6` / `#355E84` |

## 3. Typography

- **Font Stack (offline-safe, zero build-time fetch):** `Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
- **Scale:** Hero `text-4xl sm:text-5xl lg:text-[58px]` (`tracking-[-0.03em]`), Section `text-2xl sm:text-3xl`, Card `text-sm`–`text-base`, Body `text-sm` / `text-[15px] leading-relaxed`, KPIs `text-3xl font-semibold tabular-nums`.

## 4. Layout & Shell Architecture

- **Public Flagship (`/`):** Deep Evergreen (`#102B25`) hero + Warm Ivory (`#F5F1E8`) editorial canvas + crisp White (`#FFFFFF`) cards + Soft Green (`#EAF0E9`) emphasis + Deep Evergreen footer.
- **Authenticated Workspace (`/dashboard/*`):** Deep Evergreen (`#102B25`) fixed sidebar (Forest Green `#173B32` active state with restrained brass ring/icon accent), crisp White topbar, Warm Ivory (`#F5F1E8`) workspace background.

## 5. Motion & Accessibility

- `framer-motion` wrapped globally in `<MotionConfig reducedMotion="user">`.
- GPU-friendly `transform` / `opacity` transitions only; `viewport={{ once: true, amount: "some" }}`.
- Always pair semantic colors with explicit text/icons; maintain clear focus rings (`#6D9C82`) and semantic HTML landmarks.
