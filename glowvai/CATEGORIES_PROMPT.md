# GlowVai categories page

Build one mobile screen, 360 wide (works from 320 to 430), for GlowVai, a skincare and cosmetics shopping app. The finished reference is `categories.html`. It is its own page, separate from home.

**What it is for:** find the right shelf in one look and one tap. The pictures do the work.

**Not on this page:** delivery time, address, banners, offers, prices, product counts, festival art.

## Look

- Font: Metropolis for all text. The GlowVai logo is an image.
- Brand blue `#0050FF`, ink `#1B1F2A`, grey text `#5D6472`, page white.
- Top fade: `#9DB8FF` to `#D9E3FF` at 92 px to white at 176 px. Same family as the home and settings headers.
- Side margin 16. Section title 18/22 bold, 28 above, 12 below. Plain white page, no cards around sections.

## Top to bottom

1. **Title bar,** 56 px: "Categories" 24/30 bold on the left, search in a 44 px white circle on the right. It sticks. After 30 px of scroll it turns white with a thin line under it.
2. **Skin care:** two by two, 164 x 148, radius 18, gap 10. A full picture with the name on it at top left, 15 bold, in a dark shade of the room colour.
3. **Shop by concern:** arches 100 x 113 (round top, 14 px bottom corners), swipe sideways, the fourth one peeks in. Oily skin, Dark spots, Dry skin, Dull skin, Under ₹300.
4. **Makeup:** Lips, Eyes, Blush, Compact.
5. **Hair and body:** Shampoo, Hair styling, Body lotion, Body wash.
6. **Beard and perfume:** Beard wash, Beard styling, Fresh perfume, Warm perfume.
7. **Footer** on `#F2F4F9`: grey GlowVai logo, "Crafted with a blue heart in Vijayawada, India".

Sections 4 to 6 are four across, gap 10, picture ratio 20:21, radius 16, label 12.5 semibold, two lines at most.

The bottom bar is the same as home, with Categories selected.

## Pictures

Shoot every tile as one set: real products standing in a one-colour studio room, camera slightly above, soft key light from the top left, soft shadow falling to the right. Never paste flat cutouts on a coloured box. Ready files are in `category-shots/`.

| Picture | Room | Set |
|---|---|---|
| Face wash | `#FFD24D` | Round plinth, foam bubbles |
| Serums | `#C3B3FF` | Three plinths at three heights, serum drops |
| Moisturisers | `#86DDF0` | Round plinth, whipped cream swirl |
| Sunscreen | `#FFB067` | Low block, yellow sun behind, cream swirl |
| All concerns | `#A9C4FF` | White round plinth, one blue drop or cream swirl |
| All small tiles | `#E6EFFF` | No plinth, one or two products |

Only the four skin care tiles get strong colour. Everything else stays in GlowVai blue, so the page feels calm. Labels on the packs must stay readable and unchanged.

## Behaviour

- A tile opens the products page with only those products, and the choice shown as a chip that can be removed. Back returns to the same scroll position.
- Never show a tile with no products.
- A tile shrinks to 97% while pressed. No other animation.
- The cart button appears above the bottom bar only when the cart has items.
- Tap areas at least 44 px, visible keyboard focus, reduced motion respected.
