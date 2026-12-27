# Prompt: GlowVai home screen, New Year 2027

Paste everything below the line into your AI builder. Attach a screenshot of `home.html` with it.

---

Build the **Home screen** for GlowVai, a skincare and cosmetics app that delivers in **30 minutes** in Vijayawada. It is a mobile quick-commerce home with a festival theme. Follow the numbers. Do not add sections or text that are not listed.

## Base

- Design width 360. Fluid from 320 to 430; above that, centre the column on #E9EDF8.
- Font: **Metropolis** only, 400 to 700 (`@fontsource/metropolis`). The logo stays an image.
- Screen margin 12. Radius 12. White page below the hero.
- Brand #0050FF, text #2B2D33, secondary #5C6475, line #E6E9F5, product well #F7F8FD, tint #E8EFFF.

## Festival theme system

Only these change for a festival: sky gradient, sticky bar colour, cloth colour, gold accent, sale colours, hero artwork, the hero title, the banner under it, and the sale lettering. Layout, product cards, navigation and brand blue never change, so people always know where things are. Keep the theme in one block of tokens (`data-event="newyear"`) and let the server pick it by date, with a plain blue everyday theme as the fallback.

The theme fills about 60% of the first screen, then the page turns white so products are easy to compare.

**New Year 2027 tokens**
- Sky: `linear-gradient(180deg, #001C7A 0, #0037C4 26%, #0050FF 50%, #5E92FF 82%, #A9C5FF 100%)`, 452 high
- Sticky bar #003BCF, cloth #DCE7FF, deep navy #001E66
- Gold #FFD166, gold line #E3B04B. Gold is only for the festival parts, never for ordinary buttons.
- Sale band #0043D6, sale tiles #3F78F5

## Top to bottom

1. **Status bar**, 36 high, white. The phone draws it in the real app.
2. **Delivery header**, white text on the sky: "GlowVai in" 13/700; "30 minutes" 23/700 with a small "1.3 km away" chip; "HOME" bold plus the address and a down triangle, 14. Right: two 36px white circles, wallet with a ₹0 badge, and profile.
3. **Search and gender row**, 46 high, 8 gap. White search field (radius 12) with a rotating hint: Search "sunscreen". Beside it a white **Women / Men switch**, 122 wide, with a solid blue thumb that slides in 240ms.
4. **Category tabs**, scrolling sideways: 22px line icon above a 13px label, white. The active tab is bold with a 3.5px white underline.
   - Women: All, Serums, Face wash, Makeup, Moisturisers, Sunscreen, Hair, Body
   - Men: All, Beard, Face wash, Serums, Moisturisers, Sunscreen, Hair, Perfume, Body
5. Rows 3 and 4 **stick** to the top on scroll and turn solid #003BCF.
6. **Hero**, 216 high: "Happy New Year" 14.5/700; "2027" as four separate 3D gold foil balloon digits, each swaying slowly on its own timing; a navy "Shop now" button that scrolls to the sale. A white podium on each side holds two real product cutouts, which change with the gender switch.
7. **Fireworks** behind the header and hero: thin gold, white and ice-blue sparks on a canvas. No video file. Pause off screen. One still frame when reduced motion is on.
8. **Cloth**: a pale blue wavy sheet with a thin gold edge and a small gold star. On it, a 70px navy banner with a gold border: "Start 2027 with a skin scan" / "Free. It takes one selfie." with a small face-scan drawing (woman or man, by the switch).
9. **Everyday essentials**: three product cards, then a "See all products" bar with three overlapping thumbnails.
10. **Routine strip**, 66 high, #FFEFC7: four products, "Your 4-step routine", "Cleanse, treat, moisturise, protect", View.
11. **Shop by need**: 106 x 134 cards, 3px blue border, white notch label, soft colour field, two product cutouts. Women: Dark spots, Oily skin, Dry skin, Sun care. Men: Beard care, Oily skin, Dry skin, Sun care.
12. **New year sale**: blue band with a wavy dashed top, script lettering in white to gold with a navy outline. Left, one tall deal (struck MRP, big gold price, product). Right, a 2 x 2 of categories with "Up to X% OFF".
13. **One row per category**, in tab order, scrolling sideways, each with "See all".
14. **Floating dock**, 10 from the bottom: a white 60px pill with Home, Order again, Categories, Routine, and a separate 60px blue **Scan** circle. A blue "View cart, 1 item" pill sits above it once the cart has something.

## Product card

104 wide. Photo area 118 high, heart button top right. Under a thin line: pack size on the left, and an outlined blue ADD button (54 x 36) that hangs 5px outside the bottom-right corner. ADD becomes a solid blue − 1 + stepper. Below: price 18/700 with struck MRP, "15% OFF on MRP" in blue only when there is a real discount, brand and name (13.5/600, 3 lines at most), who it suits, and "30 mins" with a clock.

Use clean cutouts on the pale well for most products and full-bleed photos for a few, so the grid has rhythm.

## Behaviour

- The gender switch changes tabs, hero products, essentials, needs, sale and rows at once, without a reload, and is remembered. The cart is kept.
- A tab, need, sale tile or "See all" opens a 3-column grid under the same header.
- Search filters as you type. If the item is only sold for the other gender, show it under "Found for men" or "Found for women". If nothing matches, say so and offer "Shop all products".
- Order again is empty for new customers: "No orders yet. Products you buy will show here, so you can order them again."

## Rules for content

- Real product names, pack sizes, prices and photos from the catalogue. "Up to X%" must be calculated from it.
- No invented ratings, review counts or "bought by" numbers. The app is new; add ratings when real ones exist.
- The scan is a cosmetic estimate. Never call it a diagnosis.

## Why it is built this way

- **Jakob's law**: the same order and positions as the quick-commerce apps people already use.
- **Hick's law**: the gender switch and tabs cut the choice before people scroll.
- **Fitts's law**: search, cart, navigation and Scan sit within easy thumb reach or stay on screen.
- **Von Restorff effect**: gold appears only on New Year parts, so the offer stands out.

## Do not

Add a second font, purple, glass effects, emoji, card shadows, countdown timers, pop-ups on open, or more than one moving artwork.
