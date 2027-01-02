# GlowVai app screens: build prompt

Build the shopping screens of GlowVai, a skincare and cosmetics app that delivers in 30 minutes in Vijayawada, themed here for Sankranthi (Bhogi 14, Sankranthi 15, Kanuma 16 January 2027). The structure follows Blinkit first (delivery time header, tabs, festival banner, three products across, floating bottom bar) and Instamart second (list cards that swipe sideways). Colours, art, icons and wording are GlowVai's own, made for a young shopper: real festival photos with real products in them, one strong colour per tab, short headlines. `home.html` is the reference: match its sizes and behaviour.

Design at 360 px wide and support 320 to 430. On desktop, centre a 430 px column.

## Rules

- **Compact.** Show three products across on home and search, two beside the category rail. No full-screen cards, no text above 25 px except the home headline (33 px) and closing line.
- **White page, blue brand.** Colour lives in the header and banner, as one deep colour that changes with the tab and runs into the photo; the page is white from the photo down. ADD, links and active states stay `#0050FF` on every tab.
- **Tabs never leave this screen.** Tapping Face, Makeup or any other tab switches the feed in place.
- No Women/Men switch.
- No invented ratings, "bought by" counts, low-stock warnings or free-delivery bar. Urgency comes from real discounts and the real sale end time.

## Tokens

| Token | Value | Use |
|---|---|---|
| Blue | `#0050FF` | ADD, active states, discount text, top of the home header, cart pill |
| Deep / Navy | `#0038B8` / `#071B5C` | Pressed edge / scan strip |
| Ink / Soft | `#1B1F2A` / `#5D6472` | Text / secondary text |
| Tile / Card | `#EAF1FF` / `#F6F8FC` | Category tiles / product photo box |
| Deal yellow | `#FFD43B` | Timer, discount badges and the deal price only |
| Line | `#E4E8F0` | Borders |

Font: **Metropolis** for everything. **Syne is only in the logo**, which is an image. Delivery time 23/800, section heading 17.5/700, price 16/800, product name 13/600, small text 11.5 to 12.5. Side padding 12, gap between cards 10, gap between sections 22. Radius: product box 12, search 13, buttons 9.

## Tabs and photos

The header, search and tabs stay still. The colour cross-fades in 0.4 s, the tab slides to the centre, the photo and products change, and the page goes to the top. Category tiles, festival day tiles and "See all" on this screen do the same thing.

| Tab | Header top | Behind tabs | Text on them | Photo set | Headline |
|---|---|---|---|---|---|
| All | `#0050FF` | `#0A2F8C` | white | Blue stage, muggulu, marigolds, sugarcane, diya | Sankranthi glow sale |
| Face | `#FFCB2E` | `#E0A212` | `#2E1C00` | Marigold strings and petals | Fresh face for the festival |
| Serums | `#7048D6` | `#43277F` | white | White muggulu and diya | Glow before the family photos |
| Makeup | `#DB1F7E` | `#A80F58` | white | Silk saree with gold border, bangles, jasmine | Saree day makeup |
| Sunscreen | `#0057D6` | `#0A6BE0` | white | Terrace wall, blue sky, two kites | Kites up, SPF on |
| Moisturiser | `#B9F0EC` | `#8ADCDB` | `#063C43` | Jasmine and brass pot | Soft skin all winter |
| Hair | `#3C8527` | `#2A5A19` | white | Mango leaf toran, coconut, banana leaf | Bhogi morning hair wash |
| Body | `#B93E22` | `#C9502F` | white | Sugarcane, turmeric, marigolds | Festive bath, soft skin |
| Beard | `#15406B` | `#0B2A45` | white | Bhogi fire at dawn | Sharp by Bhogi morning |
| Perfume | `#5E2367` | `#331137` | white | Diyas at night, jasmine, cinnamon | Smell like a celebration |

Each category tab shows, in this order: the festival photo (full width, 1080 x 593), headline on its empty left half with the biggest real discount under it, chips for skin type or brand that filter in place, all its products three across, a matching row such as "Then lock it in", and category tiles. "Sort and filter" opens the products page.

## Festival photos

- One photographed set per tab: a low stone stand with two or three real products from that tab, soft light from the left, real contact shadows. Props are things people in Andhra use at Sankranthi. No people, cartoons, clip art or lettering inside the photo.
- The top 28 px of the photo fades into the header colour, so header and photo read as one piece.
- Motion is small and slow: paper kites drift on their strings on All and in the kite banner, and the diya or fire flickers on All, Serums, Beard and Perfume. Nothing else moves. Under reduced motion everything is still.
- The sets were made with an image generator, and the product cut-outs were placed on them. Reshoot with real stock when you can.

## All tab, top to bottom

1. **Header:** "GlowVai in", "30 minutes" with a white "by 6:36 pm" chip (current time plus 30 minutes), "HOME - Benz Circle, Vijayawada", account circle.
2. **Search,** 46 px, with a changing hint and a scan icon inside. Category tabs under it, in the order of the table above. Search and tabs stick on scroll.
3. **Sankranthi photo,** full width, 1170 x 936. "Sankranthi glow sale" at the top, two paper kites on the right, white "Shop the sale" button with the biggest real discount in yellow.
4. **Ready for all three days:** three photo tiles. Bhogi 14 Jan (bath and hair), Sankranthi 15 Jan (saree day makeup), Kanuma 16 Jan (kites and SPF). Each opens its tab.
5. **Price drops:** yellow countdown and a sideways row of product cards.
6. **Free skin scan** strip, 62 px, navy.
7. **Top picks:** chips (For you, Oily skin, Dry skin, Dark spots, Sun care), six cards, "See all products".
8. **On the terrace all day?** Sunrise photo with palm trees and drifting kites, then a row of sunscreens.
9. **Gifts for the family:** list cards for mom, dad and your sister, three products each, "Add all 3 for" the real total.
10. **Featured this week,** **Skin care,** **Beauty and grooming:** photo tiles and category tiles.
11. **Sankranthi sale:** deep blue panel, a round muggulu photo cut by the top right corner, four white tiles with real "Up to" discounts.
12. **Made easy:** two list cards, "4-step routine" with Add all 4, and "Good skin under ₹300".
13. **Rows** for Makeup, Beard and perfume, Hair and body. Then the closing line, return note and logo.
14. **Bottom:** floating white bar (Home, Shop, Routine, Saved) with a round blue Scan button beside it. The View cart pill floats above when the cart has items.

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

Swap the photos (`f_*`, `d_*`, `sky`, `muggu`), the headlines, the day tiles and the "all" colours, and change `SALE_ENDS`.

## Before launch

- Replace the sample address, sale end (16 January 2027, 11:59 pm), stock and prices. Prices were read from the brands' own stores on 27 December 2026.
- Check the festival dates against the Andhra Pradesh government calendar.
- Get permission for brand photos, or use images from your suppliers.
- Connect the skin scan, address change and checkout.
