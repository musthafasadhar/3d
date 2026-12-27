# GlowVai skin scan

Build three connected mobile screens, 360 wide (works from 320 to 430): **intro, scan, result**. The finished reference is `scan.html`. Open `#intro`, `#scan` or `#report` to jump to one.

**What it is for:** one selfie, then the right products in the cart.

**Feel:** the same shop as the home screen. Bright, friendly, full of real products.

**Not here:** hospital or bank-ID look, dark camera screen, head-shaped outline, neon scan lines, face mesh, robot art, 3D, long text, delivery time.

## Look

- Font: Metropolis for all text. The camera permission window is the phone's own, in the phone's own font.
- Brand blue `#0050FF`, deal yellow `#FFD43B`, ink `#1B1F2A`, soft text `#5D6472`, white.
- Problem colours: pimples pink `#FFE3EA`, dark spots yellow `#FFF0C2`, shine blue `#DCEBFF`. The same problem keeps the same colour everywhere.
- One shape repeats: **the four rounded corners of the Scan icon** in the bottom bar. They frame the faces on the intro and guide the face in the camera.
- Real people and real packs carry the design.

## 1. Intro

1. Full brand blue. White round back button.
2. "Find what suits your skin", 43 extra bold white, two lines.
3. Two laughing friends, cut out on the blue. The scan corners snap onto each face once.
4. Seven real product packs stand in a row in front of them, on the edge of the white panel.
5. White panel: "One selfie. Products picked for you.", blue button "Scan my face" (54 high), lock icon with "Your photo stays on your phone", then "For 18+. Not a medical diagnosis."

Everything fits without scrolling. The photo gives up height on small phones, never the button. Hair never touches the headline.

**Camera permission:** "Scan my face" opens the phone's own window over this screen. Never draw your own copy in the real app.

| Person taps | What happens |
|---|---|
| While using the app, or Only this time | Scan opens |
| Don't allow, first time | Same screen, "Allow the camera to scan", button "Allow camera" |
| Don't allow, second time | "Your camera is off", button "Open settings" (opens the phone's settings for GlowVai) |

If the camera is already allowed, skip the window.

## 2. Scan

One screen from start to end. Background goes from brand blue to white. Close on the left, switch camera on the right.

**Get ready.** Live camera in a large card, radius 26, 4 px white border, with the white corners and "Face inside the corners". Under it, three photo tiles with colour behind the person: **Glasses off** (pink), **Good light** (yellow), **Clean face** (blue), each with a grey tick. Button "I'm ready".

**Look here.** The model checks the camera and each tile's tick turns blue when it passes. When all pass, the corners turn yellow, the text says "Hold still", and the button counts 3, 2, 1. The photo is taken without a tap. The model cannot see whether a face is washed, so that tick means the person has read it.

If a check fails, keep that tick grey and change the text to the fix: "Turn towards the light", "Take off your glasses", "Move closer".

**Got it.** One white flash. The photo stays in the card, yellow circles land on what was found, and a yellow line runs round the card to show progress. The three tiles change to "Finding your match": eight real packs, checked one by one. The ones that suit stay with a blue tick, the rest fade. Then the result opens. Tie this to real progress of the model.

Close stops everything. If no face is found: "We could not see your face clearly", button "Try again".

## 3. Result

1. The person's photo with yellow circles (148 wide), beside it the skin type in 31 extra bold, a yellow score tag "Skin score 72/100", and "An estimate from one photo".
2. Three coloured buttons: Pimples "4 found", Dark spots "2 found", Shine "Medium". Tap one to jump to its products.
3. **Your 4-step kit**, on the blue to purple gradient of the home sale: Cleanse, Treat, Moisturise, Protect with pack and price, then a yellow button "Add all 4 for ₹1,432". It is on the first screen of a normal phone. When all are added it says "All 4 added, view cart".
4. While scrolling, one full-width coloured band for each problem, strongest first:
   - close-up cut from the person's own photo (62 square, white border)
   - "For your pimples", and one line naming the ingredient that helps
   - matching products, sideways, three visible, same card and ADD button as the home screen
5. "Keep this photo on my phone", a switch, **off** at first.
6. "Scan again", then the patch test and see-a-doctor line.

The blue cart button floats at the bottom only when the cart has items. It is the same cart as home and categories.

If nothing is found: "Your skin looks clear", then the kit. If the model is unsure about a mark, write "Not sure" in place of the count.

## Data from the skin model

The sample is `SCAN`, `FOUND` and `KIT` in `scan.html`: skin type, score, mark positions in per cent of the photo, close-up squares, product ids. Replace them with the model's result. Positions must stay in per cent so circles land correctly on every phone.

## Rules

- The photo is checked on the phone and deleted soon after, unless the person turns on "Keep this photo". Saving a scan to help improve GlowVai is a separate choice, off at first.
- Say "pimples" and "dark spots", never a disease name. Never promise a cure.
- Show only products in stock.
- Tap areas for the main actions at least 44 px, visible keyboard focus, status read aloud by screen readers, reduced motion respected.

## Pictures

In `scan-photos/`: `intro-friends`, `sample-selfie`, `tip-glasses-off`, `tip-good-light`, `tip-clean-face`. (`intro.webp` is from the old design and is not used.) They are made with AI and the people do not exist. Before launch, replace them with a real photo shoot. Never show them as customer results. Product photos need the brands' permission.
