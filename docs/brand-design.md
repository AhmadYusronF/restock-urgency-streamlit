---
name: "Restock Urgency"
description: "Tactile dark editorial design system tokens shared across Restock Urgency (Flutter Android 10+, Streamlit Split Workbench, and Landing Hub)."
---

## Overview

`Restock Urgency` pairs a grounded, tactile dark editorial aesthetic (`#151613`) with crisp lime-chartreuse (`#B5CC45`) accents and—for analytical desktop/editorial surfaces—warm bone-white (`#F6F4EC`) monograph bands with high-contrast green (`#1F5E34`).

Every interactive control uses an `8dp` (`8px`) spacing grid, `48dp+` touch targets on mobile, and resilient `1.0x–1.3x` system font scaling at `360dp` minimum width. Avoid glossy gradients or decorative noise; rely on warm charcoal surface tiers, crisp `1px` hairline borders, and semantic color paired with icon + Bahasa Indonesia text.

## Colors

```yaml
colors:
  background: "#151613"
  on-background: "#E5E7DF"
  surface: "#1D1F1A"
  on-surface: "#E5E7DF"
  surface-elevated: "#252720"
  on-surface-elevated: "#E5E7DF"
  border: "#303229"
  text-secondary: "#929587"
  primary: "#B5CC45"
  on-primary: "#151613"
  muted-accent: "#78883A"
  dark-accent: "#30391B"
  on-dark-accent: "#E5E7DF"
  warning: "#F5B841"
  warning-container: "#2B2416"
  on-warning-container: "#F5B841"
  warning-border: "#5A461C"
  error: "#FF897D"
  error-container: "#331B19"
  on-error-container: "#FF897D"
  error-border: "#692B26"
  # Bone-white analytical / editorial bands (Landing Hybrid C+B & Streamlit Dir S3)
  paper-bg: "#F6F4EC"
  paper-alt: "#EFEAE0"
  paper-ink: "#1E201B"
  paper-border: "#D6D2C4"
  paper-accent-green: "#1F5E34"
```

## Typography

Three-role pairing: **Crimson Pro** (editorial headings & hero urgency score), **Commissioner** (Bahasa Indonesia UI labels, rubrics & body), and **Spline Sans Mono** (tabular integers, bounds, `SHA-256`, and Indonesian decimal-comma scores like `69,81`).

```yaml
typography:
  display-lg:
    fontFamily: "Crimson Pro"
    fontSize: 44px
    fontWeight: 700
    lineHeight: 48px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Crimson Pro"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Crimson Pro"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 34px
    letterSpacing: -0.2px
  headline-md:
    fontFamily: "Crimson Pro"
    fontSize: 22px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.15px
  title-md:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-md:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.2px
  mono-lg:
    fontFamily: "Spline Sans Mono"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: -0.2px
  mono-sm:
    fontFamily: "Spline Sans Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout, Elevation & Shapes

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  page-margin: 16px
  nav-clearance: 104px
rounded:
  sm: 8px
  DEFAULT: 12px
  md: 16px
  lg: 20px
  full: 9999px
motion:
  state-change:
    duration: 120ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  detent-snap:
    duration: 180ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Logo Mark
2×2 rounded-square grid (`#252720` / `#303229` tiles) with a top-right **`#B5CC45`** tile containing a dark `#151613` `+` mark.

## Voice & Content Rules
- **100% Bahasa Indonesia** (`Tunda Beli`, `Pertimbangkan`, `Beli Bal`).
- Indonesian decimal comma on displayed scores (`69,81`); integer-only bounds on inputs (`0–150`, `0–600`, `1–10`, `1–3`).
- Always pair semantic colors with icon + clear Bahasa Indonesia text (never color alone).
- Honor `prefers-reduced-motion`.
