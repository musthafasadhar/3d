# GlowVai app start, new user

Build everything from opening the app to the home screen, 360 wide (works from 320 to 430). The finished reference is `start.html`. It plays by itself; refresh to see it again. Jump to one step with `#loading`, `#phone`, `#otp`, `#location`, `#face`, `#offline`.

| Who | Order |
|---|---|
| New user | Splash, loading, number, code, location, face scan, home |
| Existing user (`#existing`) | Splash, loading, home |

**Main idea:** one sky and one group of products run through everything. The sky never cuts to another colour, it only slides. The products appear while loading, then stay as the picture on the number and code screens.

**Not here:** dark blue background, spinners, percentages, sliding tutorial pages, 3D, delivery time.

## Look

- Sky, top to bottom: `#1C99FF` solid, `#3CAAFF`, `#5CB9FF`, `#78C9FF`, `#8FCFFB`, `#A4DCFD`, `#B7E3FF`, `#C7EAFE`, `#D8EFFD`, `#EAF7FF`, white. On each step it moves up or down so the solid blue is always behind white text.
- Buttons and links: `#0050FF`. Ink `#1B1F2A`. Yellow `#FFD43B` for scan marks and score.
- Font: Metropolis for all text. The logo is the new "Glowvai" drawing (SVG path in the file), never typed.
- Every step has the same white panel at the bottom, radius 26, with one main button 54 high.

## 1. Splash, 3.7 seconds

| Time | What happens |
|---|---|
| 0 to 0.7 s | The white G grows in the centre, already turning clockwise |
| to 1.2 s | It keeps turning, large |
| to 2.1 s | It slows down, gets smaller and moves to its place on the left. Three full turns in total |
| 2.0 to 2.35 s | It goes a little past upright, then settles exactly upright |
| 1.6 to 2.5 s | l, o, w, v, a, i come out from behind the G one by one |
| 2.15 to 2.8 s | The dot of the i drops and bounces once |
| 2.65 s | "Vijayawada's skincare app" fades in |

The G turns around its own centre. Logo is 252 wide. Load the home data during this time.

## 2. Loading

1. The logo moves to the top, 136 wide. "Filling your shelf", 30 extra bold.
2. Eleven real products rise from the bottom as pale blue shapes, larger than the screen width.
3. Real colour fills them from the bottom like liquid, with a moving wave on top. Tie the height of the wave to real loading. The preview takes 2.6 s.
4. When it is full, go on at once.

**No internet:** the products stay pale, "No internet", "Check your Wi-Fi or mobile data.", button "Try again".

## 3. Mobile number

1. The panel slides up and the products step back to stand on it.
2. "Skincare and makeup at your door" in white. Panel: "What's your number?", +91, number keyboard, button "Get code", Terms and Privacy Policy with links.
3. Numbers are spaced as 98765 43210 while typing. Accept a pasted +91 or a leading 0. The button turns blue at 10 digits.
4. Errors under the field: "Enter all 10 digits" or "This does not look like a mobile number".

The products get smaller when the keyboard opens. The button is never hidden.

## 4. Code

1. "Check your messages". Panel: "Enter the 6 digit code", "Sent to +91 98765 43210", "Edit".
2. Six boxes, 56 high. Read the code from the SMS automatically (Android SMS User Consent, iPhone one-time-code). No button: it checks itself after the sixth digit and the boxes turn blue.
3. Wrong code: boxes turn red and shake once, "Wrong code. Check the message and try again", boxes empty.
4. "New code in 0:30", then "Send a new code".

In the preview any 6 digits work. `000000` shows the error.

## 5. Location

1. Map of Vijayawada with the G pin. "Where should we deliver?", "We need your location to show what's in stock near you."
2. "Use my location" opens the phone's own permission window. Never draw your own copy in the real app.
3. Allowed: the map moves to the person, area name in the panel, button "Deliver here".
4. Not allowed, or "Type my address": a field and buttons for common areas. Never block the person here.
5. Outside the delivery area: "We are not here yet", with a button to get a message when GlowVai arrives. This state is not in the preview.

Use the real Google map in the app. The map in the preview is a rough drawing.

## 6. Face scan, one screen

Everything happens in the same card. "Skip" is always on the top right.

1. "Get products for your skin", two friends with scan corners on their faces, button "Scan my face", "Your photo stays on your phone. For 18+. Not a medical diagnosis."
2. The phone's camera window opens. If not allowed: "The scan needs your camera", button "Allow camera". Skip still works.
3. The card becomes the camera. Short tips change on it: "Glasses off", "Face the light", "Hold still". Corners turn yellow, 3, 2, 1, the photo takes itself.
4. Yellow circles land on what was found.
5. Panel: "Oily skin", 72/100, one line of what was found, button "Show my products".

The full result is in `scan.html`. The preview uses a sample photo and a sample result.

## 7. Home arrives

The bottom bar slides up first, then the sky fades and home builds: address and search, tabs, banner, words, characters, cards, pictures, prices, cart. 1.8 s in total. People can tap from the start. The home design is unchanged; use `home.html`.

## Rules

- Remember the step. If the person leaves in the middle, continue from there.
- Play the splash only when the app starts fresh.
- With reduced motion on, show the finished logo and use short fades only.
- Tap areas at least 44 px, visible focus, errors read aloud.

## Preview only, do not build

The status bar and the two permission windows. The people in the photos are made with AI: replace them with a real photo shoot before launch. Product photos need the brands' permission.
