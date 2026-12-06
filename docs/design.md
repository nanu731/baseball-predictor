---
name: MLB Match Predictor
description: Serif headings, ruled panels and a blue palette for baseball matchup research.
colors:
  canvas: "#f5f8fc"
  surface: "#ffffff"
  ink: "#1e3554"
  muted: "#52657d"
  line: "#ced9e7"
  accent: "#245fa6"
  control-line: "#7488a1"
  warning: "#795319"
  soft: "#e7eff9"
  probability-other: "#a5bad5"
  dark-ink: "#e8e9ec"
  dark-muted: "#a6a9b0"
  dark-canvas: "#101113"
  dark-surface: "#191b1f"
  dark-line: "#34373e"
  dark-control-line: "#727781"
  dark-accent: "#91c2ff"
  dark-warning: "#eab58c"
  dark-soft: "#272a30"
  dark-probability-other: "#747984"
  contrast-muted: "#2b4668"
  contrast-line: "#52657d"
  dark-contrast-muted: "#e6effc"
  dark-contrast-line: "#adc4e1"
typography:
  headline:
    fontFamily: 'ui-serif, Georgia, "Times New Roman", serif'
    fontSize: "clamp(1.7rem, 4vw, 3rem)"
    fontWeight: 750
    lineHeight: 1.05
    letterSpacing: "-.035em"
  title:
    fontFamily: 'ui-serif, Georgia, "Times New Roman", serif'
    fontSize: "2rem"
    fontWeight: 500
    lineHeight: 1.15
  body:
    fontFamily: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: ".875rem"
    fontWeight: 400
    lineHeight: 1.5
  metadata:
    fontFamily: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: ".8125rem"
    lineHeight: 1.5
rounded:
  control: "3px"
  dark-control: "6px"
  panel: "0"
spacing:
  xs: ".3rem"
  sm: ".5rem"
  compact: ".75rem"
  md: "1rem"
  lg: "1.25rem"
  section: "1.5rem"
  gutter: "2rem"
components:
  button:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: ".6rem .75rem"
  field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: ".6rem .75rem"
  game:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.panel}"
    padding: "1rem 1.25rem"
  tab:
    backgroundColor: "transparent"
    textColor: "{colors.muted}"
    rounded: "{rounded.panel}"
    padding: ".75rem 1rem"
  tab-selected:
    textColor: "{colors.ink}"
  tab-hover:
    backgroundColor: "{colors.soft}"
---

# Design System: MLB Match Predictor

## Overview

**Creative North Star: "A shared format, in blue"**

Use the owner's NBA Match Predictor typography and layout: serif display headings, system body text, a compact ruled header and square matchup panels. The baseball identity uses dark blue ink and restrained blue accents on a pale blue-white canvas and white surfaces in light mode. Dark mode matches the NBA predictor’s charcoal canvas, raised neutral surfaces, pale text and restrained dividers, with MLB’s blue accent.

**Key Characteristics:**
- Serif page and section headings with system sans body text.
- Compact ruled header and horizontal underlined tabs.
- Square matchup panels with aligned tabular probabilities.
- Blue interaction states and explicit written availability messages.

## Colors

The frontmatter records the implemented palette.

### Primary
- **Blue ink:** headings, principal text, structural rules and favored-team probabilities.
- **Accent blue:** selected-tab underline, focus outlines, chart marks and positive values.

### Neutral
- **Blue-white canvas and white surface:** page background and matchup or control surfaces.
- **Muted blue:** supporting text, labels and secondary matchup values.
- **Soft line:** dividers and table rows.
- **Control line:** visible control boundaries and scrollbars.
- **Soft blue:** tab hover fill.
- **Probability other:** the lighter segment of matchup probability bars.

### Status
- **Warning:** unavailable market values and designated chart results. Status meaning also appears in words.

### Appearance

Light mode uses the unprefixed palette; dark mode uses the `dark-` equivalents. The Appearance selector offers Light, Dark and System, with Light as the default. System follows the operating system preference. The selected appearance persists when browser storage is available and synchronizes across tabs. Invalid or unavailable stored preferences fall back to Light.

Higher-contrast preference uses the `contrast-` text and divider tokens in light mode and `dark-contrast-` tokens in dark mode. Brand and team marks retain a pale neutral backing with dark blue ink in dark mode. Dark header, panel and footer rules use the divider color instead of bright text ink.

## Typography

Page and section headings use the serif stack; body text, controls, third-level headings and numerical values use the system sans stack. Body text has tabular numerals. Third-level headings use (1.2rem) at weight (700). Supporting details use (.875rem); metadata uses (.8125rem).

Team names use (1rem) at weight (550), increasing to (750) for the favored team. Probabilities use `clamp(1.8rem, 3.5vw, 2.7rem)`, line height (1), weight (500) and tracking (-.04em); favored probabilities use weight (800). Favored emphasis therefore remains visible beyond color.

At and below (700px), the masthead heading becomes (1.25rem), section headings (1.65rem), team names (.95rem) and probabilities (2rem).

## Layout

The centered outer container has a maximum width of (1240px), including side gutters of (2rem). Header, navigation, content and footer share these edges. The header uses (1.25rem) top and (1rem) bottom padding with a (3px) ink rule. The brand mark is (2.7rem) square.

Games use two equal columns with a (1rem) gap. Charts use two columns; market summaries use three. Archive filters use four columns. At and below (900px), charts become one column and archive filters become two.

At and below (700px), gutters become (.9rem), games and market summaries become one column, and game gaps become (.75rem). The header uses (.9rem) top and (.7rem) bottom padding with a (1.75rem) brand mark. Header actions wrap onto a full-width row, with Appearance and Refresh at opposite ends when space permits. Date arrows each retain (44px) of width, with the field filling the space between them. The team filter fills its row.

Navigation stays in one horizontally scrollable row. Wide tables scroll within their containers; probability charts fit the available width. Market comparison tables become labeled, two-column rows on narrow screens. Guide content and ordinary paragraphs use a maximum measure of (74ch); Guide factors remain a single text column.

## Elevation & Depth

Surfaces are flat. Ink rules, light dividers and contrasting surfaces establish hierarchy without elevation shadows. The selected-tab inset shadow serves only as an underline.

Interactive elements transition background color, text color and brightness over (160ms), and scale over (150ms). Hover-capable pointers receive brightness feedback; active controls scale to (.97) and darken. Reduced-motion preference removes transitions, animation, active scaling and smooth scrolling.

## Shapes

Controls use subtly rounded corners; game panels, chart panels and tabs remain square. Game panels have a (2px) top ink rule and a (1px) bottom divider, without side borders. Chart panels have a (1px) border and a (3px) top ink rule. Metadata labels have no badge background or rounded enclosure. In dark mode, controls and tabs use (6px) corners; brand and team marks have a pale neutral backing with (6px) corners and (2px) padding. Selected tabs use the raised surface color. Hover states use a neutral fill without dimming text.

## Components

### Header and navigation

Keep the serif wordmark, Appearance selector and outlined Refresh data action in a compact header. Appearance and Refresh share an action row with a (1rem) gap; the Appearance label and select have a (.5rem) gap. Both groups wrap when enlarged text needs more room; the Appearance group can shrink without forcing page overflow. Primary navigation is Games, Track record and About. Highest preseason win chance, saved sportsbook prices and historical performance remain secondary destinations with stable URLs; their tab appears only while selected. Each game offers an explanation and saved-price disclosure. Tabs use muted text, with ink text and a (3px) blue inset underline for the selected tab. Desktop tabs have a (1rem) gap; narrow tabs have no gap and use (.7rem .5rem) padding with metadata-size text.

Use tablist, tab and tabpanel semantics with `aria-selected`, linked labels and one selected tab in the tab order. Left and right arrows wrap through tabs; Home and End select the first and last tab. Keyboard selection moves focus and displays the matching panel.

### Buttons and fields

Native controls use visible borders, the control radius and a minimum height of (44px). Buttons use weight (650) and half opacity when disabled. Date and select fields retain native behavior and visible labels. Refresh uses a transparent background and an ink border in light mode, or the control border in dark mode. Keyboard focus uses a (3px) blue outline with a (3px) offset.

### Game panels

Use square white surfaces, token padding and top/bottom rules. At the narrow breakpoint, padding becomes (.85rem 1rem). Align each team logo, name and probability in a row; use its abbreviation if the image fails. Weight and color emphasize the favored team. Probability bars are (12px) high and include a midpoint marker. Supporting notes use dividers; disclosures retain a minimum height of (44px).

### Notices and empty states

Availability notices are compact text on the page canvas, with supporting details in muted ink. Season notes sit between light horizontal rules. Empty states span the game grid and use left-aligned text with (1rem) vertical padding. Keep unavailable forecasts, freshness and historical replay explicit in words.

### Results and Guide

Evidence summaries wrap. Tables use transparent backgrounds, aligned tabular values and light row dividers; numeric columns align right and first columns align left. Charts use ruled square panels. Guide sections use the readable text measure, plain headings, lists and disclosures; factor descriptions have no panel enclosure.

## Do's and Don'ts

### Do:
- **Do** preserve the reference typography, spacing and ruled geometry with the blue palette.
- **Do** retain visible keyboard focus, keyboard tab navigation and controls at least 44px high.
- **Do** align numerical comparisons with tabular numerals and emphasize favored teams with weight as well as color.
- **Do** express freshness, unavailable forecasts and historical replay in words.

### Don't:
- **Don't** replace square game panels with rounded cards or add elevation shadows.
- **Don't** expand the compact header into a separate filled masthead.
- **Don't** encode unknown starters or stale projections only in color.
- **Don't** populate design previews with invented player names, scores or model results.

## Information hierarchy

Games lead with the date, teams and probabilities. Keep the 2026 input season, omitted daily information and fixed-pairing limitation visible. Saved/preview and public-verification labels remain beside estimates. Track record preserves the distinction between recorded forecasts and historical tests. The archive uses one team filter, shows date fields only for selected-date ranges, and hides unavailable analyses and unnecessary pagination. Technical diagnostics, downloads and experimental analyses use labelled disclosures. Saved prices retain quote timestamps, exact lines and the research-only warning; positive arithmetic is not a validated betting recommendation. Saved snapshot views show an available-date selector only when saved dates exist. Date, model, team and page links and keyboard navigation remain supported.
