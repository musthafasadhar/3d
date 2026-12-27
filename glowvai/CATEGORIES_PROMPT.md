# GlowVai categories page

Build one mobile screen, 360 wide (works from 320 to 430), for GlowVai, a skincare and cosmetics shopping app. The finished reference is `categories.html`. It is its own page, separate from home.

**What it is for:** find the right shelf in one look and one tap.

**Not on this page:** delivery time, address, offers, prices, product counts, festival art, 3D renders, arches, drawn props.

## Look

- Font: Metropolis for all text. The GlowVai logo is an image.
- Brand blue `#0050FF`, ink `#1B1F2A`, tile `#EAF1FF`, page white.
- Top fade: `#9DB8FF` to `#D5E0FF` at 90 px to white at 190 px, the same family as home and settings.
- Side margin 12. Section title 17/21 bold, 22 above, 12 below. No cards or boxes around sections.
- One tile colour for the whole page. The products bring the colour.

## Top bar (sticks)

1. "Categories" 22/28 bold on the left, search icon on the right. 50 px high.
2. Section tabs, 44 px high: Skin, Makeup, Hair, Body, Men, Perfume, Brands. A tap scrolls to the section. The blue tab follows the page while scrolling.

After 24 px of scroll the bar turns white with a soft shadow.

## Sections

| Section | Tiles |
|---|---|
| Skin care | Face wash, Cleansing balm, Toner, Serum, Moisturiser, Sunscreen, Under eye, Face masks, Face scrubs, Acne patches, Night cream, Lip balm |
| Shop by skin concern | Acne, Oily skin, Dark spots, Dry skin, Tan removal, Fine lines |
| Shop by ingredient | Niacinamide, Salicylic acid, Vitamin C, Alpha arbutin, Retinol, Peptides, AHA and BHA, Squalane |
| Makeup | Lipstick, Lip gloss, Lip liner, Kajal, Eyeliner, Mascara, Eyeshadow, Brows, Foundation, Concealer, Compact, Blush, Primer, Setting mist, Nail polish, Nail remover |
| Hair care | Shampoo, Conditioner, Hair serum, Hair fall, Hair wax, Hair spray, Hair colour, Curl care |
| Bath and body | Body wash, Body lotion, Soap, Deodorant, Body sunscreen, Talc, Body scrubber, Scalp massager |
| Men's grooming | Men's face wash, Beard wash, Beard oil, Beard wax, Trimmers, Beard pen, Beard shaping, Dermaroller |
| Perfume | Fresh, Citrus, Spicy, Oud, Roll-on, Body spray, Gift sets, All perfumes |
| Shop by brand | Dot & Key, Minimalist, SUGAR, The Derma Co, Beardo |

Then the footer on `#F2F4F9`: grey GlowVai logo, "Crafted with a blue heart in Vijayawada, India".

**Category tile:** four across, gap 8. Picture 80:86, radius 12, label 12/15 semibold, centred, two lines at most.

**Concern tile:** three across, square photo that fills the tile, radius 12, label 13 semibold.

**Ingredient:** text buttons, 44 px high, radius 10, on `#EAF1FF`.

**Brand:** sideways list, photo 152 x 108, name under it, the third one peeks in.

The bottom bar is the same as home, with Categories selected.

## Pictures

- Use the brands' real product photos only. No 3D and no AI-made products.
- Category tiles: one to three real packs, cut out cleanly, standing on one line, the tallest at the back, filling about 85% of the tile. One soft shadow. Makeup keeps its real colour swatch.
- Concern and brand tiles: the brand's own full photo, cropped so no advertising text or badge shows.
- Never stretch or recolour a pack, and keep its label readable.
- Ready files are in `category-photos/`.

## Behaviour

- A tile opens the products page with only those products, and the choice shown as a chip that can be removed. Back returns to the same scroll position.
- Never show a tile with no products.
- A picture dims slightly while pressed. No other animation.
- The cart button appears above the bottom bar only when the cart has items.
- Tap areas at least 44 px, visible keyboard focus, reduced motion respected.
