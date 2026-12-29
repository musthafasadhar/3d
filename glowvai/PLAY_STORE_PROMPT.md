# GlowVai Play Store cards: prompt

Make 6 Google Play phone screenshots (1080x1920 PNG, no alpha), one feature graphic (1024x500 PNG, no alpha) and one app icon (512x512 PNG) for GlowVai, a skincare and cosmetics delivery app in Vijayawada.

## Look
- All 6 cards are cut from one 6480x1920 picture, so sky, clouds and hill run on from card to card. A balloon pin crosses from card 4 to card 5.
- Sky: #0A5BFF at the top, #2B86FF, #7CC0FF, #CBE8FF at the horizon. Real rendered clouds. A real 3D grass hill with orange and yellow marigolds.
- Everything 3D is modelled and rendered in Blender (Cycles), with one soft light from the upper left.
- Text: Metropolis ExtraBold 800, white, 136px, line height 0.98, letter spacing -0.045em, centred. One short headline per card, never over a person. The logo is the Glowvai drawing, not typed text.
- Phones show real GlowVai screens, never invented ones.

## Cast (original designs)
- Girl: black bun, happy closed eyes, three swirls of cream on her face, gold earrings, pink terry hoodie, hands by her cheeks.
- Man: curly black hair, full beard, round eyes looking at his phone, blue terry hoodie, taking a selfie.
- Mascot: fluffy yellow bird relaxing with cucumber slices on its eyes.

## Cards
1. "Get your GLOW at your door". GLOW is four foil balloons: pink G, orange L, white O with blue dots, yellow W with smileys. Real products stand in the grass below.
2. "All your skincare in one app". Categories screen inside a tilted balloon frame, white with blue dots.
3. "Know your skin from a selfie". Scan screen shows the man's own selfie, and he stands in front holding his phone.
4. "Products that suit your skin". Result screen with the 4-step kit, girl at the bottom right.
5. "Relax, track it live". Live map, arrival time and delivery code all visible, mascot peeking from below.
6. "Pay by UPI or cash". Payment screen, gold rupee coin.

Feature graphic: logo, "Skincare at your door", girl and mascot on the hill. Icon: white G on #0050FF, full square (Play rounds the corners).

## Google Play rules to keep
No ranking words (#1, best, popular), no prices or offers in headlines, no "download now". Screens must match the real app. 2 to 8 phone screenshots.

## Files
`play-store/` has the final images. `play-store/source/pano.html` is the layout (open it 6480x1920 and cut every 1080px). `play-store/source/blender/` has the 3D scripts (Python `bpy`).
