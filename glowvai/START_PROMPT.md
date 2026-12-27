# GlowVai app start

Build what happens from tapping the app icon to the home screen, 360 wide (works from 320 to 430). The finished reference is `start.html`. Tap the icon to play it. Open `#splash`, `#welcome`, `#loading` or `#offline` to jump to one.

| Who | Order |
|---|---|
| First time, or signed out | Splash, welcome, loading, home |
| Opened before | Splash, loading, home |

**Main idea:** one blue layer runs through everything. It opens from the icon, holds the logo, becomes the welcome screen, then shrinks into the circle behind the products. Loading already has the home header's colours, so home appears with no white flash.

**Not here:** spinners, progress percentages, sliding tutorial pages, 3D, sound, a splash that waits longer than it needs to.

## Look

- Font: Metropolis for all text. The logo is a drawing (SVG path in the file), never typed text.
- Brand blue `#0050FF`, yellow `#FFD43B`, ink `#1B1F2A`, headline on light `#1B1464`, white.
- Real product photos only.

## 1. Splash, 1.7 seconds

| Time | What happens |
|---|---|
| 0 to 0.34 s | Blue opens from the app icon to full screen. The white g grows with it |
| 0.34 to 0.58 s | The g holds in the centre |
| 0.58 to 1.0 s | The g moves left and "lowvai" comes out from behind it. Logo 214 wide |
| 0.83 to 1.1 s | "Vijayawada's skincare app" fades in, 16 semibold |
| to 1.73 s | Hold |

On Android 12 and later the system shows its own splash first. Give it the white g on `#0050FF`, so the two join with no jump. On iPhone use a launch screen with the same blue and the same g.

Start loading the home data while the splash plays.

## 2. Welcome, first time only

1. The logo moves up and shrinks to 120 wide. Blue stays.
2. "Skip" on the top right. It opens home without signing in; ask for the number at checkout or before a skin scan.
3. "Skincare and makeup at your door", 32 extra bold, centred, two lines.
4. Two rows of square product photos, radius 18, moving slowly in opposite directions, 46 seconds a loop.
5. White panel slides up: "Your mobile number", field with +91 and the number keyboard, blue button "Continue" (54 high), then the Terms and Privacy Policy line with links.

Everything fits without scrolling. The photos give up height on small phones and when the keyboard opens.

Accept a pasted +91 or a leading 0. If the number is wrong, write "Enter a 10 digit mobile number" under the field. In the real app, Continue opens the SMS code screen. That screen is not in this file.

## 3. Loading

1. The blue shrinks into a circle, 208 wide, in 0.46 s. Behind it are the home colours: `#9DB8FF`, `#BDBFFF`, `#EFCFFF`, white, at the same heights as on home.
2. A real product stands on the circle, 222 high. Every 0.64 s it tilts away and the next one tilts in. The circle changes colour with it: blue, yellow `#FFD43B`, pink `#FF7DB2`, orange `#FF9448`.
3. "Good skin is on the way", 21 bold.
4. When home is ready, the bottom bar slides up first. 0.42 s later home starts.

The preview shows three products. In the real app, stop as soon as home is ready, even after one. If home is ready before the splash ends, skip this screen.

**No internet:** the circle turns grey, "No internet", "Check your Wi-Fi or mobile data.", button "Try again".

**Slow, more than 8 seconds:** keep the products changing and write "Slow internet, still trying".

## 4. Home arrives, 1.4 seconds

The circle closes and the home screen builds in this order. Each part starts before the last one ends.

1. Delivery time and address, search, then tabs from left to right
2. Banner background, then the words, then the characters one by one
3. Skin scan card and section titles, with empty product cards
4. Product pictures from left to right, then their prices and ADD buttons
5. Cart button, only if the cart has items

People can tap and scroll from the start of this step. Never lock the screen for the animation. The home design itself is unchanged; use `home.html` and `HOME_PROMPT.md`.

## Rules

- Play the full splash only when the app starts fresh. When someone comes back to an open app, show the screen they left.
- If the phone is set to reduced motion, use short fades only.
- Text size, focus outline and screen reader messages work on every step.

## Preview only, do not build

The dark phone screen with the icon, the "First time / Opened before" switch, the status bar, and the "Replay" link at the top of home.

Product photos need the brands' permission before launch.
