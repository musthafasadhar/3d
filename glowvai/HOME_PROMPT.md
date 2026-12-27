# GlowVai home screen: build prompt

Build the home screen of GlowVai, a skincare and cosmetics app that delivers in 30 minutes in Vijayawada. It launches in the first days of January 2027. `home.html` is the reference: match its spacing, colours and behaviour. Design at 360 px wide; it must work from 320 to 430. On desktop, centre a 430 px column.

## Rules

- Do not copy another app's header, colours or card shapes. Blinkit and Instamart are references for shopping habits only (search at the top, sideways offers, add on the card, cart bar at the bottom).
- No Women/Men switch anywhere. People shop by skin need and category.
- No balloons, confetti, glitter, script lettering, wavy edges, glass effects or soft grey shadows.
- Never show invented ratings, "bought by" numbers, low-stock warnings or a free-delivery target. Urgency comes only from real price drops and the real sale end time.
- One bold thing on the screen: the 2027 poster. Everything else stays quiet.

## Look

| Token | Value | Use |
|---|---|---|
| Blue | `#0050FF` | Logo, Add buttons, savings, active tab, sale poster |
| Ink | `#10182C` | Text, dark buttons, cart bar, timer |
| Soft text | `#5A6275` | Brand, size, old price |
| Apricot | `#FFD5C0` | Header, poster floor, routine section |
| Ice / Sand / Blush | `#E9F0FF` / `#F5F1EA` / `#FFEDE4` | Grounds behind products, fixed per category |

Font: **Metropolis** for all text (400 to 800). **Syne is only in the logo**, which is an image. Sizes: delivery line 22, section heading 21, poster heading 25, price 17, product name 14.5, small text 12.5 to 13.5. Side padding 16. Radius: poster 22, product image 18, category and search 16, button 11 to 14. Tap targets are at least 44 px high, counting padding.

## Order of the screen

1. **Header**, flat apricot. GlowVai logo left, account icon right. Below it "30 min to Benz Circle" with an arrow to change address, then "Order now, it arrives by 6:36 pm", worked out from the current time plus 30 minutes.
2. **Search**, 52 px high, white, sticks to the top on scroll. A dark **Scan** button sits inside it and opens the skin scan.
3. **Promo posters**, 304 x 368, swipe sideways, the next one always peeks. The apricot header colour runs behind the top 172 px and stops in a clean line.
   - New Year sale: blue, a giant "2026" whose last digit rolls to 7 once on load, real products standing on an apricot floor, "Up to 59% off", Shop sale.
   - Skin scan: close-up skin photo with one marked spot, "See what your skin needs", Scan for free.
   - Strawberry Bright serum: full photo, price, Add.
   - Good skin under ₹300: four products with Add on each row, See all.
4. **Price drops** (FOMO): heading, days/hrs/min/sec timer, then 266 x 142 cards with photo, name, "You save ₹1,300", old price, new price, Add.
5. **Shop by skin need**: chips (Top picks, Oily skin, Dry skin, Dark spots, Sun care) above a two-column product grid, then See all.
6. **Your 4-step routine**, on apricot: pick Oily skin, Dry skin or Dark spots. Four products stand on a dark shelf (Cleanse, Treat, Moisturise, Protect) with prices, a total, and Add all four.
7. **All categories**: 3 x 3 tiles with a real product each.
8. **Product rows**: Makeup, Sunscreen, Beard and perfume, Hair and body.
9. **Closing card**: delivery photo, "At your door in 30 minutes", 7-day exchange or refund.
10. **Bottom bar**: Home, Shop, Scan (raised blue button), Routine, Saved. The cart bar sits above it only when the cart has items: two product photos, item count, total, savings, View cart.

## Product card

Photo on its category ground, heart top right, white Add button overlapping the photo's bottom edge. Then brand and size, name (two lines at most), who it suits, price, struck old price, "Save ₹90". Hide the old price and saving when there is no discount. Add becomes a − 1 + stepper in the same place.

## Behaviour

- Search filters by brand, name, type and use as you type. Empty results say what to try next.
- Cart, saved items and chosen skin survive a reload.
- Under reduced motion, show 2027 straight away with no animation.
- Every icon button has a label. Focus rings are visible.

## Changing the festival

Change `data-event`, its four colours (`--ground`, `--poster`, `--poster-ink`, `--floor`), the first poster's content and `SALE_ENDS`. Nothing else moves.

## Before launch

- Replace sample data: address, sale end (3 January 2027, 11:59 pm), stock and prices. Prices were read from the brands' own stores on 27 December 2026.
- Get permission for each brand's photos, or use the images your suppliers give you.
- Connect Scan, address change and checkout; they open short sheets here.
