# Glowvai admin panel

File: `admin.html`. One self-contained page, no build step. All data in it is sample data.

- Style: operations CRM. Navy side menu, white top bar, soft grey page, white panels with 8px corners. #0050FF for main buttons, links, routes and the selected item. Inter font, 13.5px text, 44px table rows, small status labels in green, amber, red and blue.
- Menu: Operations, Vendors, Riders, Customers, Catalogue, Marketing, Analytics, Administration. Also an "All services" menu and search (Ctrl K). On a phone: menu button and bottom shortcuts.
- Orders: board (New, Packing, Ready, Out for delivery) with drag and drop, or list with every status. Packing is a tick list per item.
- Assigning: manual shows riders ranked with a reason. Automatic runs when an order is packed. Rules: nearest, fewest orders or best rating, distance limit, orders per rider, cash limit.
- Live map: vendors, riders and drops. Rider day history with replay. Movement here is a demo. For real use, the rider app must send its GPS position, with the rider's consent.
- Onboarding: four stages each for vendors and riders, with a checklist that must be finished before the next step.
- Policy cases: warn, suspend 7 days or terminate, with a reason and one appeal.
- Face data: consent is shown for each person, photos are blurred until opened, each view is logged, and data can be deleted.
- Metrics: ATV = sales / orders. LTV = ATV x orders per customer in 12 months. MRR = sales from repeat customers in the month (there is no subscription). ARR = MRR x 12.
- Pattern: every list has saved views, search, filter, sort, select, export and pages. Orders, customers, vendors, riders, products and refund claims open a full record page with details, actions, notes and history.
- Most changes show a message with Undo and are written to the activity log.

To convert: `S` holds the data (replace with your database), `N` is the menu, `L` defines each list, `REC` the record pages, `V` the other pages, `X`, `F` and `C` the actions (connect each to your API). Check sign in, roles and every action on the server. The sign in screen here is only a design.

Icons: Lucide (ISC licence). Font: Inter (SIL Open Font License).
