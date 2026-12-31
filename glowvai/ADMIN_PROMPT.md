# Glowvai admin panel

File: `admin.html`. One self-contained page, no build step. All data in it is sample data.

- Style: corporate CRM. Inter font, white and grey surfaces, #0050FF only for main buttons, links and the selected item. Simple line icons.
- Menu: side menu in groups, an "All services" menu, and search (Ctrl K). On a phone: menu button and bottom shortcuts.
- Pattern: every list has saved views, search, filter, sort, select, export and pages. Orders, customers, vendors, riders, products and refund claims open a full record page with details, actions, notes and history.
- Most changes show a message with Undo and are written to the activity log.

To convert: `S` holds the data (replace with your database), `N` is the menu, `L` defines each list, `REC` the record pages, `V` the other pages, `X`, `F` and `C` the actions (connect each to your API). Check sign in, roles and every action on the server. The sign in screen here is only a design.

Icons: Lucide (ISC licence). Font: Inter (SIL Open Font License).
