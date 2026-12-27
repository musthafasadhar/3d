# Prompt: GlowVai account screen

Paste everything below the line into your AI builder (Claude, Cursor, v0, Figma Make, Lovable). Attach a screenshot of `account.html` with it.

---

Build the **Account screen** for GlowVai, a skincare app with a skin scan and quick delivery in Vijayawada. It is a long scrolling mobile settings page. Follow the numbers exactly. Do not add sections, cards, icons or text that are not listed.

## Canvas

- Design width 360. Fluid from 320 to 430; above 430, centre the column.
- Font: **Metropolis** for all text, weights 400, 500, 600 and 700. It is free but not on Google Fonts: install `@fontsource/metropolis` from npm, or embed the woff2 files. Fallback: Montserrat.
- The GlowVai logo is an image. Never retype it in Metropolis.
- Screen margin, card padding and the gap between cards are all **12px**. This one number creates the rhythm, so do not vary it.
- Card radius 12px. White cards sit on a pale grey page. No card shadows.

## Colour

| Role | Light | Dark |
|---|---|---|
| Brand fill | #0050FF | #0050FF |
| Brand as text or border | #0050FF | #86A9FF |
| Page | #F5F6FB | #0D101A |
| Card | #FFFFFF | #181C29 |
| Text | #2B2D33 | #EEF0F7 |
| Secondary text | #5C6475 | #A3ABBF |
| Divider | #F3F3F9 | #232838 |
| Chevron | #A9ACB8 | #6A7188 |
| Tint (pill, icon well, icon fill) | #E8EFFF | #22305A |
| Pressed row | #F2F5FF | #20263A |

Blue appears only in the header, links, the NEW row, the version pill and the main button. Ordinary rows and icons stay neutral.

## Header gradient

One vertical, straight, two-stop fade on the page itself, behind the status bar:
`linear-gradient(180deg, #0050FF 14px, #F5F6FB 236px)`
It ends level with the phone number. No third colour, no glow, no blur, no curve. In dark mode it fades to #0D101A.

## Type

| Element | Size | Weight | Letter spacing |
|---|---|---|---|
| Your account | 22 | 700 | 0.02em |
| Phone number | 12 | 400 | 0.01em |
| Section heading | 16.5 | 700 | 0.03em |
| Row label | 14.5 | 600 | 0.035em |
| Tile label | 14.5 | 600 | 0.03em |
| Banner title | 12 | 600 | 0.02em |
| Banner link | 11.5 | 600 | 0 |
| Update subtitle | 13.5 | 400 | 0.035em |
| LIGHT value | 12 | 600 | 0.035em |
| Version pill | 11.5 | 600 | 0.035em |
| NEW tag | 11.5 | 700 | 0.035em |

The slight letter spacing is part of the look. Keep it.

Sentence case everywhere, except LIGHT and NEW.

## Layout, top to bottom (y at 360 wide)

1. **Status bar**, 0 to 40. White text. The phone draws this in the real app.
2. **Back button**: 38px white circle, 16 from the left, 42 from the top, 18px arrow. Tap area 48px.
3. **Avatar**: 92px white circle, centred, top at 100, solid person glyph 42 wide in the text colour.
4. **"Your account"**, centred, line box 196 to 224. **Phone number** 226 to 244.
5. **Birthday banner**, top 255, height 56. Fill `linear-gradient(90deg, #F0F4FF, #E3EBFF 48%, #CFDDFF)`. Left, 16 in: "Add your birthday" and below it "Enter details" in blue with a small solid triangle. Right: a two-tier cake cropped by the bottom edge, blue sponge, white dripping icing, one blue striped candle with a warm orange flame. The flame is the only warm colour on the screen.
6. **Three tiles**, top 323, height 96, 9px gaps. 32px duotone icon above a centred label: Your orders (basket with a pump bottle and jar), GlowVai Money (tilted wallet with ₹), Need help? (two speech bubbles). Labels wrap to two lines; never cut them with "…".
7. **App update card**, height 64. 33px tinted well (radius 8) with a phone icon; "App update available" over "Bug fixes and improvements"; version pill on the right.
8. **Appearance**, height 46. Sun icon, value LIGHT in blue, down chevron.
9. **Skin preferences**, height 46. The one highlighted row: 1px #0050FF border, `0 0 7px` glow of the brand at 26%, solid blue NEW tag (radius 4), chevron.
10. **Scan your skin**, height 46.
11. **Your information**: Address book, Saved routines, Your wishlist, GST details, E-gift cards, Your skin results.
12. **Payment and coupons**: Payment settings, GlowVai Money, Claim gift card, Your collected rewards.
13. **Your scan data**: How your scan works, Manage saved scans.
14. **Other information**: Share the app, About us, Partner with GlowVai, Account privacy, Notification preferences, Manage beta program.
15. **Log out**, alone in its own card, 24px gap above it instead of 12.
16. **Footer**, 52 below: the GlowVai wordmark, 78 wide, in #B4B6C0, with the version number under it. 84px of empty space at the end.

Each group (11 to 14) is one card: a 50px heading, then 47px rows with full-width 1px dividers between them.

## Row

Icon 18px, 12 from the card's left edge; label starts 42 from the edge; chevron 11px, 14 from the right. The whole row is one button.

## Icons

One hand-matched line set: 20 grid, 1.4 stroke, round caps and joins, neutral text colour. Tile icons are larger (32) and duotone, with one part filled in the tint. No emoji. No coloured squares behind row icons.

## Behaviour

- Rows and tiles change to the pressed colour in 120ms. Tiles and banner scale to 0.97.
- Appearance opens a bottom sheet with Light, Dark and Same as phone. The choice applies at once and is remembered.
- Log out opens a bottom sheet: "Log out of GlowVai?", "You'll need your phone number to log back in.", with Stay logged in and Log out.
- Sheets slide up in 240ms, radius 20 on the top corners. No other animation, and none on page load. Respect reduced motion.
- Visible keyboard focus. Tap targets at least 44px. Text contrast at least 4.5:1.

## Why it is built this way

- **Jakob's law**: people already know this layout from Blinkit and similar apps, so keep the order and position of things.
- **Hick's law**: 18 settings sit in 4 named groups instead of one long list.
- **Fitts's law**: full-width rows; the three most used actions are the largest targets, near the top.
- **Von Restorff effect**: only one row has a coloured border. A second one would cancel the first.
- **Error prevention**: Log out is set apart and asks first.

## Do not

Add purple, extra gradients, glass effects, card shadows, coloured icon tiles, a second font, a coloured word in a heading, or marketing copy.
