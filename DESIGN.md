---
name: MLB Match Predictor
description: A readable scorebook character for baseball matchup research.
colors:
  canvas: "#f6f5f1"
  surface: "#fff"
  ink: "#172b3d"
  muted: "#526171"
  line: "#d9dedb"
  accent: "#206349"
  warning: "#795319"
  control-hover: "#e8eee9"
  control-active: "#dbe6df"
  notice: "#eee9de"
  notice-copy: "#684b24"
  tag: "#edf1ef"
typography:
  headline:
    fontFamily: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: "2rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-.025em"
  title:
    fontFamily: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: "1.5rem"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "-.02em"
  body:
    fontFamily: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: ".8125rem"
    fontWeight: 600
    lineHeight: 1.55
rounded:
  tag: "4px"
  control: "7px"
  notice: "10px"
  game: "12px"
spacing:
  xs: "4px"
  sm: "8px"
  compact: "12px"
  md: "16px"
  grid: "20px"
  lg: "24px"
  gutter: "28px"
  xl: "32px"
  section: "40px"
  empty: "48px"
components:
  button:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "9px 14px"
  button-hover:
    backgroundColor: "{colors.control-hover}"
  button-active:
    backgroundColor: "{colors.control-active}"
  field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "9px 14px"
  game:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.game}"
    padding: "24px"
  notice:
    backgroundColor: "{colors.notice}"
    textColor: "{colors.warning}"
    rounded: "{rounded.notice}"
    padding: "20px 24px"
  tag:
    backgroundColor: "{colors.tag}"
    textColor: "{colors.muted}"
    rounded: "{rounded.tag}"
    padding: "4px 7px"
---

# Design System: MLB Match Predictor

## Overview

**Creative North Star: "Scorebook character"**

The existing identity combines a warm paper canvas, navy masthead and restrained green interaction states. System sans type and tabular numeric values keep matchup information readable without decorating the data. Preserve the visual relationship to the owner's NBA app while retaining the baseball context.

**Key Characteristics:**
- Warm canvas and flat white game panels.
- Restrained green for navigation, links and focus.
- Readable system typography with aligned numerical values.
- Compact summaries with expandable matchup detail.

## Colors

The frontmatter records the implemented palette; color names describe their roles rather than creating a new identity.

### Primary
- **Accent green:** selected navigation, links, focus outlines and matchup disclosure controls.

### Neutral
- **Warm canvas:** page background.
- **White surface:** controls, game panels and results table.
- **Navy ink:** masthead background and principal text.
- **Muted slate:** descriptions, metadata and labels.
- **Soft line:** panel borders, separators and table rows.
- **Control hover and active:** subtle state feedback on ordinary buttons.
- **Tag surface:** quiet metadata labels.

### Status
- **Warning ink and notice copy:** explanatory text inside the warm notice surface. Status meaning also appears in words.

## Typography

Use the system sans stack in the tokens. Headings use modest scale and tight tracking; body text keeps a comfortable line height. Supporting text ranges from (.75rem) tags and team-side labels to (.875rem) notes. Game team names use (1.125rem) at weight (650). Probability values use (1.5rem) at weight (650), with tabular numerals; on narrow screens they use (1.25rem). Main headings reduce to (1.65rem) on narrow screens.

## Layout

The outer container has a maximum width of (1256px), including side gutters of (28px), leaving a (1200px) content area. At and below (700px), gutters become (20px). The game grid uses two equal columns with a (20px) gap, then one column at that breakpoint. Panels have zero minimum width so long content can fit their grid tracks.

Toolbars wrap with grouped date controls and visible field labels. Navigation remains a single horizontally scrollable row on small screens. Results tables have their own horizontal scroll container. Explanatory copy uses readable measures around (74–75ch), with notices allowing longer lines. Preserve shared container edges and the implemented spacing rhythm.

## Elevation & Depth

The interface has no shadows. White surfaces, quiet borders and the navy masthead provide separation. There is no decorative motion: ordinary buttons transition background and text color over (.15s); reduced-motion preference disables transitions and smooth scrolling.

## Shapes

Game panels and empty states use the game radius; controls have smaller, gently curved corners. Notices and tags have their own restrained radius tokens. Game panels and controls use a (1px) solid border; empty states use a dashed border. Navigation buttons have square corners and an active bottom border of (3px).

## Components

### Buttons and fields

White native controls use the control radius, token padding and a minimum height of (44px). Buttons use weight (600), subtle hover/active fills and half opacity when disabled. Fields retain familiar native date and select behavior. All keyboard-focusable elements use a green outline of (3px) with a (3px) offset. Date arrows remain separately labeled controls.

### Navigation

Muted labels sit above a shared divider. The selected section uses green text and a green bottom border; selected state also uses `aria-pressed`. Tabs use (24px) gaps, reduced to (22px) on narrow screens. Retain horizontal scrolling when the labels cannot fit.

### Game panels

Use flat white panels with quiet borders and game radius. Padding reduces from (24px) to (20px) at the narrow breakpoint. Team names and tabular probabilities align across each row. Metadata tags remain quiet. Matchup disclosures have a minimum height of (44px); dividers separate supporting notes from the central matchup.

### Notices and empty states

Notices use the warm notice surface with warning text, plus a written explanation. Empty states span the game grid, use centered copy, a dashed border and generous padding. Preserve explicit unavailable and freshness messages; do not imply a forecast through styling alone.

### Results

Evidence summaries wrap; metrics use tabular numerals, right-aligned numeric columns and left-aligned first columns. The surrounding scroll container keeps wide tables within the page.

## Do's and Don'ts

### Do:
- **Do** preserve the warm canvas, navy masthead and restrained green interaction states.
- **Do** retain visible keyboard focus and controls at least 44px high.
- **Do** keep numerical comparisons aligned with tabular numerals.
- **Do** express freshness, unavailable forecasts and historical replay in words.

### Don't:
- **Don't** add decorative shadows or decorative motion to the established flat system.
- **Don't** encode unknown starters or stale projections only in color.
- **Don't** populate design previews with invented player names, scores or model results.
