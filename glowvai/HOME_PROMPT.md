# GlowVai app screens: build prompt

Build the shopping screens of GlowVai, a skincare and cosmetics app that delivers in 30 minutes in Vijayawada, launching in the first days of January 2027. The structure follows Blinkit first (delivery time header, tabs, festival banner, three products across, floating bottom bar) and Instamart second (list cards that swipe sideways). Colours, art, icons and wording are GlowVai's own. `home.html` is the reference: match its sizes and behaviour.

Design at 360 px wide and support 320 to 430. On desktop, centre a 430 px column.

## Rules

- **Compact.** Show three products across on home and search, two beside the category rail. No full-screen cards, no text above 23 px except the banner art and closing line.
- **White page, blue brand.** No pink, peach or cream backgrounds. Light blue appears only in the header, banner and small tiles.
- No Women/Men switch.
- No invented ratings, "bought by" counts, low-stock warnings or free-delivery bar. Urgency comes from real discounts and the real sale end time.

## Tokens

| Token | Value | Use |
|---|---|---|
| Blue | `#0050FF` | ADD, active states, discount text, sale panel, cart pill |
| Deep / Navy | `#0038B8` / `#071B5C` | Pressed edge / scan strip, big sale tile |
| Ink / Soft | `#1B1F2A` / `#5D6472` | Text / secondary text |
| Sky | `#C9DDFF` | Header and banner |
| Tile / Card | `#EAF1FF` / `#F6F8FC` | Category tiles / product photo box |
| Deal yellow | `#FFD43B` | Timer and "Up to % off" tags only |
| Line | `#E4E8F0` | Borders |

Font: **Metropolis** for everything. **Syne is only in the logo**, which is an image. Delivery time 23/800, section heading 17.5/700, price 16/800, product name 13/600, small text 11.5 to 12.5. Side padding 12, gap between cards 10, gap between sections 22. Radius: product box 12, search 13, buttons 9.

## Home, top to bottom

1. **Header:** "GlowVai in", "30 minutes" with a white "by 6:36 pm" chip (current time plus 30 minutes), "HOME - Benz Circle, Vijayawada", account circle.
2. **Search,** 46 px, with a changing hint and a scan icon inside. Category tabs under it: All, Face, Makeup, Hair, Body, Beard, Perfume. Search and tabs stick on scroll.
3. **New Year banner,** 176 px: glossy blue 3D "2027", "New Year glow sale", "Up to 59% off", Shop now. Real products stand on white ground at both sides, thin white fireworks behind.
4. **Free skin scan** strip, 62 px, navy.
5. **Price drops:** yellow countdown and a sideways row of product cards.
6. **Top picks:** chips (For you, Oily skin, Dry skin, Dark spots, Sun care), six cards, "See all products".
7. **Featured this week:** 112 x 136 framed photo tiles.
8. **Skin care** and **Beauty and grooming:** category tiles, four across, some double width.
9. **New Year sale panel:** full-width blue, one tall deal tile and four category tiles with yellow tags.
10. **Made easy:** two list cards, "4-step routine" with Add all 4, and "Good skin under ₹300".
11. **Rows** for Makeup, Beard and perfume, Hair and body. Then the closing line, return note and logo.
12. **Bottom:** floating white bar (Home, Shop, Routine, Saved) with a round blue Scan button beside it. The View cart pill floats above when the cart has items.

## Product card

Photo box with a border and a heart. The ADD button overlaps the bottom right edge of the photo, pack size on its left. Then price with struck MRP, "15% OFF on MRP" in blue (only if discounted), brand and name (three lines at most), who it suits. ADD turns into a − 1 + stepper of the same size. Tapping the photo or name opens the product page.

## Products page

White bar with back, category name, product count and search. A 78 px category rail on the left stays in place, with round photos and a blue marker on the current one. On the right: filter chips (Lowest price, On offer, Under ₹300, skin needs that exist in this category), then two cards across. Filters combine.

## Product page

Photo 288 px high with a heart, "More from" the brand, name, pack, a small table (Good for, Delivery, Returns), Similar products, and a fixed bottom bar with price, saving and ADD.

## Search, routine, saved, cart

- Search opens its own page with suggested words and categories, and filters as you type. Empty results say what to try.
- Routine: pick a skin type, see four numbered steps, add all four.
- Cart opens as a sheet with steppers, item total and savings.
- Cart, saved items and skin type survive a reload. Back returns to the same scroll position.
- Label every icon button, keep focus rings, and switch animation off under reduced motion.

## Changing the festival

Change `data-event`, `--sky`, the banner art and text, and `SALE_ENDS`.

## Before launch

- Replace the sample address, sale end (3 January 2027, 11:59 pm), stock and prices. Prices were read from the brands' own stores on 27 December 2026.
- Get permission for brand photos, or use images from your suppliers.
- Connect the skin scan, address change and checkout.
