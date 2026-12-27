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

Each category tab shows: a 164 px banner (headline left, three real products as tilted die-cut stickers right, yellow "up to % off" badge), chips for skin type or brand that filter in place, all its products three across, a matching row such as "Then lock it in", and category tiles. "Sort and filter" opens the products page.

## All tab, top to bottom

1. **Header:** "GlowVai in", "30 minutes" with a white "by 6:36 pm" chip (current time plus 30 minutes), "HOME - Benz Circle, Vijayawada", account circle.
2. **Search,** 46 px, with a changing hint and a scan icon inside. Category tabs under it, in the order of the table above. Search and tabs stick on scroll.
3. **2027 banner,** 196 px, sticker-pack style. Four chunky glossy 3D digits, each tilted with a white sticker edge: pink 2, yellow smiley as the 0 wearing star-shaped pimple patches, purple 2, blue 7. They drop in one by one on load. Under them "New year, who glows?", a dark pill button "Shop the sale", real products as stickers, a yellow badge with the biggest real discount, two small stars and a daisy.
4. **Free skin scan** strip, 62 px, navy.
5. **Price drops:** yellow countdown and a sideways row of product cards.
6. **Top picks:** chips (For you, Oily skin, Dry skin, Dark spots, Sun care), six cards, "See all products".
7. **Featured this week:** 112 x 136 framed photo tiles.
8. **Skin care** and **Beauty and grooming:** category tiles, four across, some double width.
9. **The 2027 sale:** full-width blue to violet panel with the smiley beside the title, one tall deal tile and four tiles in pink, mint, yellow and lavender.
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

Change the All tab's gradient, the four digit images, the banner text and `SALE_ENDS`. The category tabs stay the same all year.

## Before launch

- Replace the sample address, sale end (3 January 2027, 11:59 pm), stock and prices. Prices were read from the brands' own stores on 27 December 2026.
- Get permission for brand photos, or use images from your suppliers.
- Connect the skin scan, address change and checkout.
