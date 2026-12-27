# GlowVai app screens: build prompt

Build the shopping screens of GlowVai, a skincare and cosmetics app that delivers in 30 minutes in Vijayawada, launching in the first days of January 2027. The structure follows Blinkit first (delivery time header, tabs, festival banner, three products across, floating bottom bar) and Instamart second (list cards that swipe sideways). Colours, art, icons and wording are GlowVai's own, made for a Gen Z shopper: sticker art, candy colours, short playful headlines. `home.html` is the reference: match its sizes and behaviour.

Design at 360 px wide and support 320 to 430. On desktop, centre a 430 px column.

## Rules

- **Compact.** Show three products across on home and search, two beside the category rail. No full-screen cards, no text above 23 px except the banner art and closing line.
- **White page, blue brand.** Colour lives in the header and banner, as a gradient that changes with the tab and fades to white before the products start. ADD, links and active states stay `#0050FF` on every tab.
- **Tabs never leave this screen.** Tapping Face, Makeup or any other tab switches the feed in place.
- No Women/Men switch.
- No invented ratings, "bought by" counts, low-stock warnings or free-delivery bar. Urgency comes from real discounts and the real sale end time.

## Tokens

| Token | Value | Use |
|---|---|---|
| Blue | `#0050FF` | ADD, active states, discount text, sale panel, cart pill |
| Deep / Navy | `#0038B8` / `#071B5C` | Pressed edge / scan strip, big sale tile |
| Ink / Soft | `#1B1F2A` / `#5D6472` | Text / secondary text |
| Tile / Card | `#EAF1FF` / `#F6F8FC` | Category tiles / product photo box |
| Deal yellow | `#FFD43B` | Timer, discount badges and the deal price only |
| Line | `#E4E8F0` | Borders |

Font: **Metropolis** for everything. **Syne is only in the logo**, which is an image. Delivery time 23/800, section heading 17.5/700, price 16/800, product name 13/600, small text 11.5 to 12.5. Side padding 12, gap between cards 10, gap between sections 22. Radius: product box 12, search 13, buttons 9.

## Tabs and gradients

The header, search and tabs stay still. The gradient cross-fades in 0.4 s, the tab slides to the centre, the banner and products change, and the page goes to the top. Category tiles and "See all" on this screen do the same thing.

| Tab | Header top | Behind tabs | Banner | Headline ink | Headline |
|---|---|---|---|---|---|
| All | `#9DB8FF` | `#BDBFFF` | `#EFCFFF` | `#1B1464` | New year, who glows? |
| Face | `#FFC928` | `#FFDC5E` | `#FFF0A8` | `#5A3A00` | Clean face era |
| Serums | `#A995FF` | `#C3B4FF` | `#E6DCFF` | `#32169A` | Serum szn |
| Makeup | `#FF8FBE` | `#FFADCF` | `#FFD6E6` | `#96084F` | Soft launch your lips |
| Sunscreen | `#FF9F54` | `#FFBB80` | `#FFE0BC` | `#8A3200` | SPF or nothing |
| Moisturiser | `#6FD3EE` | `#98E2F3` | `#D0F4FA` | `#014F66` | Stay dewy |
| Hair | `#74DDA6` | `#9BEABF` | `#D3F8E1` | `#04553A` | Good hair, loading |
| Body | `#FF9C8C` | `#FFB8AA` | `#FFDFD6` | `#8C2316` | Soft skin club |
| Beard | `#93AFD6` | `#B2C7E4` | `#DCE7F5` | `#18345E` | Beard, but better |
| Perfume | `#CC86F2` | `#DCA8F8` | `#F2D8FF` | `#5C0F86` | Smell expensive |

Each category tab shows, in this order: the 120 px animated New Year banner, then the 164 px category banner (headline left, three real products as tilted die-cut stickers right, yellow "up to % off" badge), chips for skin type or brand that filter in place, all its products three across, a matching row such as "Then lock it in", and category tiles. "Sort and filter" opens the products page.

## New Year banners

A looping scene directly under the tabs, on every tab. It sits above the category banner and never replaces it. Every loop is 3.6 seconds and joins without a jump.

**The GlowVai crew:** glossy 3D skincare characters with black hose arms and legs, white gloves, simple faces and party hats. No brand names on them. They hop on the beat, wave and blink.

**Lettering:** a small Metropolis line in the tab's headline ink, then a big line in Shrikhand (drawn as shapes, not live text), white with a thick edge in the same ink. Letters hop one after another.

**Ground:** soft white drifts that fade into the tab colour, so the banner runs into the one below with no line between them.

| Tab | Lettering | Left | Right |
|---|---|---|---|
| All | Happy New Year | Six of the crew waving on Prakasam Barrage, blinking lamps, coloured fireworks, a duck on the river | |
| Face | Start 2027 with a / Fresh face | Face wash tube, bubbles | Party popper firing |
| Serums | New year, / New glow | Serum bottle | Alarm clock ringing at midnight |
| Makeup | Midnight-ready / Party lips | Lipstick | Disco ball swinging, light spots |
| Sunscreen | Say hi to the / First sun | Sun in sunglasses rising | Sunscreen tube |
| Moisturiser | Here is to / Dewy days | Cream jar | Gift opening |
| Hair | New year, / New hair | Shampoo bottle | Party popper firing |
| Body | Splash into the / Soft life | Rubber duck on waves | Lotion bottle, bubbles |
| Beard | Walk in with a / Fresh trim | Bearded face | Alarm clock ringing |
| Perfume | New year, / Smell rich | Perfume bottle | Gift opening |

Ready-made GIFs are in `banners/newyear-*.gif` (540 px wide, 45 frames). In the app, prefer the live version in `home.html`: it is sharper, smoother and much lighter. The home GIF has no button; place a real one on top. Under reduced motion, show the scene still.

## All tab, top to bottom

1. **Header:** "GlowVai in", "30 minutes" with a white "by 6:36 pm" chip (current time plus 30 minutes), "HOME - Benz Circle, Vijayawada", account circle.
2. **Search,** 46 px, with a changing hint and a scan icon inside. Category tabs under it, in the order of the table above. Search and tabs stick on scroll.
3. **Happy New Year banner,** 238 px, animated. See the next section. Its button is "Shop the sale" with the biggest real discount in yellow.
4. **Free skin scan** strip, 62 px, navy.
5. **Price drops:** yellow countdown and a sideways row of product cards.
6. **Top picks:** chips (For you, Oily skin, Dry skin, Dark spots, Sun care), six cards, "See all products".
7. **Featured this week:** 112 x 136 framed photo tiles.
8. **Skin care** and **Beauty and grooming:** category tiles, four across, some double width.
9. **The 2027 sale:** full-width blue to violet panel with the smiley beside the title, one tall deal tile and four tiles in pink, mint, yellow and lavender.
10. **Made easy:** two list cards, "4-step routine" with Add all 4, and "Good skin under ₹300".
11. **Rows** for Makeup, Beard and perfume, Hair and body. Then the closing line, return note and logo.
12. **Bottom:** floating white bar (Home, Categories, Routine, Saved) with a round blue Scan button beside it. The View cart pill floats above when the cart has items.

## Product card

Photo box with a border and a heart. The ADD button overlaps the bottom right edge of the photo, pack size on its left. Then price with struck MRP, "15% OFF on MRP" in blue (only if discounted), brand and name (three lines at most), who it suits. ADD turns into a − 1 + stepper of the same size. Tapping the photo or name opens the product page.

## Categories page

Opens from Categories in the bottom bar. It joins two screens people already know: the home header (All tab gradient, delivery time, address, sticky search, no tabs) and the settings page (white cards, radius 14, 12 px apart, on `#F5F6FB`). Skincare, cosmetics and personal care only.

1. **New Year banner,** 116 px: "Welcome to the / Glow store", serum bottle and cream jar waving. It fades into the grey page.
2. **Shop by skin need:** arch tiles, 93 x 116, swipe sideways. Two-tone wall and floor, a white plinth, two real products, name and product count. Oily skin aqua, Dry skin coral, Dark spots yellow, Sun care orange, Under ₹300 lavender: the same colours as the home tabs.
3. **Skin care** (tint `#E6ECFF`): Face wash, Serums, Moisturisers, Sunscreen.
4. **Makeup** (`#FFE1ED`): Lips, Eyes, Blush and powder, All makeup.
5. **Shop by ingredient:** two across, 68 px high, name, what it helps with, product at the right. Niacinamide, Salicylic acid, Vitamin C, Hyaluronic acid, Ceramides, Kojic and arbutin.
6. **Hair and body** (`#DDF6E8`): Shampoo, Hair serum and wax, Body lotion, Body wash.
7. **Beard and perfume** (`#E1EAF6`, `#F0E2FF`): Beard wash, Beard wax and trim, Fresh perfume, Warm perfume.
8. **Brands:** bordered tiles with product and count. Then "See all products".
9. **Footer:** large grey GlowVai logo, "Crafted with a blue heart in Vijayawada, India".

Category tiles are four across, 76 px picture, two real products, label under it in two lines at most. Every tile opens the products page already filtered, with the choice shown as a chip that can be removed. Back returns to the same place. Never show a tile that has no products.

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

Swap the crew's hats, the lettering and the fireworks for the new festival, and change `SALE_ENDS`. With no festival, remove the animated banner from the category tabs; the category banner under it stays all year.

## Before launch

- Replace the sample address, sale end (3 January 2027, 11:59 pm), stock and prices. Prices were read from the brands' own stores on 27 December 2026.
- Get permission for brand photos, or use images from your suppliers.
- Connect the skin scan, address change and checkout.
