# Glowvai App UI — Design System & Screen Rules

Frame: **390 × 844** (iPhone 14/15 base), exported @2x (780 × 1688). One PNG per screen in `screens/`, the HTML source in `html/`.

## Type (three families, each with one job)
| Role | Family | Use |
|---|---|---|
| Brand / display | **Syne 700** (800 only for the `glowvai` wordmark) | Splash, onboarding headlines, AI-scan moments, big brand statements. Never body text, never prices, never buttons. |
| UI | **Plus Jakarta Sans 400–800** | Everything functional: ETA, prices, buttons, lists, forms, banner headlines. Headlines 800 with −0.04em tracking. |
| Human accent | **Instrument Serif italic** | One emotional word in a headline (e.g. "Know your skin *before* you buy"). Max once per screen. |

Scale: 10 · 11 · 12 · 13 · 14 · 15 · 16 · 18 · 20 · 24 · 28 · 31. Section titles 18/800. Body 13–14/500. Meta 11–12/600 muted.

## Color
- Brand `#0050FF`; header gradients `#0040E6 → #2F72FF` with a soft `#8FDCFF` glow blob.
- Ink `#151A25`, muted `#6B7385`, line `#E6E9F0`, app bg `#F5F7FB`.
- Price highlight `#FFE15A` (flash prices, ₹99 store), success `#0E9F6E`, danger `#E5484D`.
- **Tab worlds** (Chrome-style tabs on Home re-skin header + first panel): For You blue · Skincare teal `#00798A` · Men midnight `#070F24` (dark panel) · Makeup rose `#B3134F` · Hair violet `#3F22C9` · Deals orange `#E8430F` · Seasonal (Christmas) pine `#0B3D2E` + gold.
- Blue is the identity, not the wallpaper: use it for primary CTAs, the active state, AI moments, and the default header. Content surfaces stay white/neutral.

## Glass
Glass (`.glass`) only on top of a gradient or photo: header chips (wallet, scan), hero tags, AI-scan card chips, camera overlays. Never glass on a white surface.

## Components (src/lib.js)
`statusBar`, `homeInd`, `wordmark`, `blob` (Glow — the AI buddy), `packshot` (catalogue product art), `productCard`, `bottomNav`, `topBar`, `viewCart`, `sheet`, `avatar`, `glowBg`, `numpad`, `icon` (Lucide, 2px stroke).
- Radii: inputs/buttons 14–16, cards 18–24, sheets 28, chips full.
- Primary button 54px tall, full width, blue gradient + blue shadow. One primary per screen.
- Bottom nav: Home · Categories · **Glow Scan** (raised center) · Deals · Orders. Profile lives in the home header (top-right avatar), matching quick-commerce convention.
- Product card: tinted shot tile, discount ribbon, heart, ADD (outlined blue) → stepper (filled blue), ETA chip, 2-line name, size, price + struck MRP.

## UX laws applied
- **Jakob's law** — header with ETA + address + wallet + profile, search on top, category tabs, floating "View cart" pill: the pattern Indian quick-commerce users already know.
- **Hick's law** — one primary action per screen; secondary actions are ghost/text.
- **Fitts's law** — 44px+ targets; primary CTAs in the thumb zone at the bottom.
- **Miller's law** — scan report shows 4 markers, routine shows 4 steps.
- **Von Restorff** — FOMO elements (timers, "only 3 left", yellow price tags) are the only warm accents on cool screens.
- **Peak-end rule** — order placed, scan complete and delivered screens get the character/celebration moment.
- **Doherty threshold** — skeleton/progress states for scan analysis and payment.
- **Honesty** — scan results are "cosmetic insights, not medical advice"; ETA always reads from serviceability ("Standard · tomorrow" when Express can't serve).

## Imagery
- People & campaign photography: Unsplash (free licence), in `assets/photos`.
- 3D characters in `assets/chars` are cut from the user's Pinterest references — **placeholders only**; commission or license originals before launch.
- Products are fictional brands rendered as packshots (Glowvai Lab, Dermaroot, CeraCalm, Aqualis, Kesar & Co., NORTHMAN, Velvetine, Haircode, Pure Tulsi).
