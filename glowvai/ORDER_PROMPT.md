# GlowVai order flow

Build everything from the cart to the delivered bag, 360 wide (works from 320 to 430). The finished reference is `order.html`. It starts on home with three products already in the cart. Refresh to start again.

Jump to one screen: `#cart` `#pay` `#upi` `#failed` `#placed` `#track` `#ride` `#door` `#delivered` `#orders` `#order` `#invoice` `#help` `#chat` `#rider` `#empty`

**Order of screens**

Home, cart, payment, order placed, live map, code at the door, delivered.

| Payment | What happens |
|---|---|
| UPI | The UPI app opens, then order placed, then the map |
| Cash on delivery | Order placed, then the map. The map also has "Pay now" by UPI |

## Look

- Metropolis for all text. The logo is always the drawing.
- `#0050FF` for buttons and the route. Ink `#1B1F2A`, soft text `#5D6472`, pale blue `#EAF1FF`.
- Yellow `#FFD43B` is only for the delivery code, so it is found at once.
- White pages. Sections are split by a pale band 8 high, not by boxes inside boxes.
- One main button at the bottom of each screen, 54 high, radius 15.
- Order placed and Delivered use the sky from the app start.

## 1. Cart

From top to bottom:

1. "Arrives by 6:12 pm" and a bar for free delivery: "Add ₹120 more for free delivery".
2. Products with photo, size, plus and minus, price and old price.
3. "Add more items" goes back to home.
4. "Goes well with these": the next step for the skin, not more of the same. Face wash suggests a serum, a serum suggests a sunscreen.
5. Delivery instructions: hold to record a voice note, don't ring the bell, don't call me, leave with guard, pet at home, and a field for gate, floor or landmark.
6. Tip your rider: ₹20, ₹30, ₹50. Tap again to remove.
7. Bill: items, delivery, packing, tip, to pay, what you save.

Always at the bottom: the address with "Change", then the total and "Choose payment".

Empty cart: "Your cart is empty" and "Start shopping".

## 2. Payment

Only two ways: UPI and cash on delivery.

- UPI: PhonePe, Google Pay, Paytm, another UPI ID. Use the real logos. Show only the apps on the person's phone.
- Remember the last choice.
- The button says what happens: "Pay ₹1,094" or "Place order".

**While UPI is open:** "Approve ₹1,094 in PhonePe" with the time left. Ask your payment company for the result. Never trust the phone alone.

**Failed:** "The payment did not go through", then "Try again" or "Pay cash on delivery". The cart stays full. In the preview, type `fail@upi` as the UPI ID to see it.

## 3. Order placed, 3 seconds

The person's own products drop into a white GlowVai bag one after another, and the bag bounces once. Then the map opens by itself.

## 4. Live map

The map fills the top. The white panel scrolls over it. From top to bottom:

1. "Arriving in 14 min", what is happening now, "On time", and a bar in four parts.
2. The 4 digit code on yellow.
3. The rider with name, bike number, chat and call.
4. For cash: "Keep ₹1,094 ready" with "Pay now".
5. The products, then the address with the instructions.

| Step | Title | Below it |
|---|---|---|
| Packing | Arriving in 27 min | Packing your bag. "Cancel" is shown only here |
| On the way | Arriving in 14 min | Ravi has your bag |
| Close | Arriving in 2 min | Ravi is almost there |
| At the door | Ravi is here | Collect your bag |

- The map follows the rider and comes closer near the house. The road already done turns pale.
- If the rider is late, change the time and "On time" to "10 min late". Do not hide it.
- If the person goes back to home, a bar above the menu shows the time and "Track".
- Send a notification when the rider leaves, is close, and is at the door.
- Use Google Maps with the rider's real position. The map in the preview is a drawing.

## 5. The 4 digit code

1. Your server makes a new code for each order. Never make it on the phone.
2. The customer sees it as soon as the order is placed: "Tell it only when you get the bag".
3. At the door the code becomes large. The rider types it in the rider app.
4. Right code: the boxes turn blue and the order is delivered.
5. Wrong code: the rider can try 5 times, then support helps.
6. "Leave with guard": the text changes to "Share it with your guard".
7. Do not send the code to the rider app. Only the server checks it.

## 6. Delivered

"Delivered in 27 minutes", the bag, five stars for the rider, "Done", "See order", "Report a problem".

## 7. Orders and invoice

- **Your orders** opens from the person icon on home in this preview. In the app it is Account, then Your orders. A running order is on top with "Track order". Old ones have "Order again".
- **Order details:** products, bill, how it was paid, address, instructions, invoice, report a problem.
- **Invoice:** seller, GST number, order number, tax for each product, CGST and SGST, total, "Save as PDF".

## 8. Help and chat

- **Help** has 14 ready answers in four groups: delivery, payment, returns, products.
- **Chat** starts with buttons that fit the order now. Typing also finds the ready answers.
- Broken, wrong or missing product: choose the product, say what is wrong, then a new one or money back. Ask for a photo when it is broken.
- "Talk to a person" is always there. No answer found also leads there.
- Skin reaction: always say to stop using it, rinse, and see a doctor if it does not settle.
- Chat with the rider is separate and has quick messages. Calls hide both phone numbers.

## Rules

- Tap areas at least 44 high, visible focus, new messages read aloud.
- With reduced motion on, nothing drops or slides.
- If the app closes, open the running order again from the server.

## Before launch, replace these samples

- Your company name, address and GST number (`SELLER`).
- GST rate of each product. Ask your accountant.
- Delivery ₹25, free from ₹499, packing ₹6 (`FEE`).
- Refund time, 48 hour rule and return rules in the answers (`FAQ`).
- Rider, addresses, old orders and the person in chat.
- UPI logos: follow the brand rules of each company. Product photos need the brands' permission.
- In the preview the whole trip takes about 40 seconds (`T`).
