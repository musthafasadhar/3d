# GlowVai skin scan

Build three connected mobile screens, 360 wide (works from 320 to 430): **intro, scan, report**. The finished reference is `scan.html`. Open `#intro`, `#scan` or `#report` to jump to one.

**What it is for:** one selfie, then the right products in the cart.

**Not here:** neon scan lines, face mesh, robot art, 3D, percentages for every problem, long text, delivery time.

## Look

- Font: Metropolis for all text. The GlowVai logo is an image. The camera permission window is the phone's own, in the phone's own font.
- Brand blue `#0050FF`, ink `#1B1F2A`, soft text `#5D6472`, pale blue `#EAF1FF`, white.
- Real photos carry the design. The interface stays quiet.
- A mark on skin is always a white circle: 26 for a pimple, 18 for a dark spot. Shine is a dashed white outline.

## 1. Intro

1. Full-width portrait on a `#9DB8FF` family blue wall. Her white shirt fades into the white page. Close on the left, white logo in the centre.
2. Three circles appear on her real marks, one after another, once. Two have labels: "Pimple", "Dark spot".
3. "See what your skin needs", 28 extra bold. One line under it.
4. Button "Scan my face", 52 high.
5. Lock icon, "Your photo stays on your phone". Then "For 18+. A skin check, not a medical diagnosis."

Everything fits without scrolling. The photo gives up height on small phones, never the button.

**Camera permission:** "Scan my face" opens the phone's own window over this screen. Never draw your own copy in the real app.

| Person taps | What happens |
|---|---|
| While using the app, or Only this time | Scan opens |
| Don't allow, first time | Same screen, "Allow the camera to scan", button "Allow camera" |
| Don't allow, second time | "The camera is off", button "Open settings" (opens the phone's settings for GlowVai) |

If the camera is already allowed, skip the window.

## 2. Scan

**Tips.** The camera is already on behind a white panel: "Before you scan", three photos in a row (4:5, radius 12): **Glasses off, Good light, Clean face**. Button "I'm ready". Show it on every first scan of the day. The ? icon opens it again.

**Line up.** Live camera, full screen, darker outside a head-shaped outline. One instruction at the top: "Fit your face in the outline". Three checks above the shutter turn white with a blue tick when the model passes them: Good light, No glasses, Centred. When all pass, the outline turns blue, the text says "Hold still", the shutter counts 3, 2, 1 and takes the photo. The shutter also works by hand. Switch camera is on the right.

If a check fails, change the instruction to the fix: "Turn towards the light", "Take off your glasses", "Move closer".

**Checking.** One soft white flash, the photo freezes. A white panel shows four squares: Forehead, Cheeks, Nose, Chin. A frame moves over each part of the face, its square fills with that close-up, and circles land on what was found. Then the report opens. Tie this to real progress of the model. Close stops it.

If no face is found: "We could not see your face clearly", button "Try again".

## 3. Report

1. Title bar: back, "Your skin report", date and time.
2. The person's own photo with every mark circled. Tap a circle to jump to its section.
3. Filter buttons: All, Pimples 4, Dark spots 2, Shine. They show only those marks on the photo.
4. Two facts side by side: skin type, skin score of 100. Under them, "Both are estimates from one photo."
5. One section for each thing found, strongest first:
   - close-up cut from the person's photo (84 square, radius 14), name, where it is, level as three bars with a word: Low, Medium or High
   - one line on what helps, naming the ingredient
   - products that match, sideways, two and a half visible, same card and ADD button as the rest of the app
6. "Your daily routine" on pale blue: Cleanse, Treat, Moisturise, Protect. Button "Add all 4 for ₹1,432". It becomes "View cart" when all are added.
7. "Keep this photo on my phone", a switch, **off** at first.
8. "Scan again", then the patch test and see-a-doctor line.

The blue cart button floats at the bottom only when the cart has items. It is the same cart as home and categories.

If nothing is found: "Your skin looks clear today", then the routine. If the model is unsure about a mark, write "Not sure" in place of the level.

## Data from the skin model

The sample is the `SCAN` and `FOUND` objects in `scan.html`: skin type, score, marks with type and position in per cent of the photo, close-up squares, level, product ids. Replace them with the model's result. Positions must stay in per cent so circles land correctly on every phone.

## Rules

- The photo is checked on the phone and deleted soon after, unless the person turns on "Keep this photo". Saving a scan to help improve GlowVai is a separate choice, off at first.
- Say "pimples" and "dark spots", never a disease name. Never promise a cure.
- Show only products in stock.
- Tap areas at least 44 px where marks are not touching, visible keyboard focus, status read aloud by screen readers, reduced motion respected.

## Pictures

`scan-photos/` holds five sample photos made with AI. The people do not exist. Before launch, replace them with a real photo shoot or keep them only as decoration, never as customer results.
