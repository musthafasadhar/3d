# Glowvai admin panel

File: `admin.html`. One self-contained page, no build step. All data in it is sample data.

- Look: same as the app. Metropolis, blue #0050FF, white cards, 3D pictures, few words, 16px text, 44px taps.
- Laptop: left menu with 9 items. Phone: bottom bar (Home, Orders, Map, Chats, All).
- Every tool is at most two taps away, or found with "Find anything" (Ctrl K).
- Every change shows a message with Undo.

Pages: home, orders, map, chat, products, offers, banners, reviews, stores, riders, customers, students, team, sales, refunds, payouts, cash, push, installs, scans, email, referral, control, areas, activity, all.

To convert: the `S` object holds the data (replace with your database), `V` draws each page, `X` and `F` are the actions (connect each to your API). Check the passcode and every action on the server. The lock screen here is only a design.
