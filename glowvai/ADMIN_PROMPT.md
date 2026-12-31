# Glowvai admin panel

File: `admin.html`. One self-contained page, no build step. All data in it is sample data.

- Style: compact enterprise tool. Dark top bar, white side menu, thin borders, 3px corners, no shadows on panels. Inter font, 13px text, 32px table rows, 28px buttons. Status is a small dot with plain text. #0050FF for actions, links, the selected item and chart data. Red only for late or a real problem.
- Little text: numbers sit in one strip with only the change beside them. Hover a number or chart for the detail.
- Visuals: line chart, column funnel, bars inside table cells, time left bars, target bars, heat map, rider trip timeline, live map. No pie charts, no sparkline cards, no coloured pills.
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
