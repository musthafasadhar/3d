# GLOW — User (Customer) App: Systems Build Prompt

> **Prerequisite:** read `00_SHARED_PLATFORM_CONTEXT.md` first. Its invariants, glossary, data model, order lifecycle and engineering standards apply here and are not repeated.
>
> **Scope:** every backend system and the client behaviour that powers the **customer journey**: login → location → serviceability → face scan → recommendations → home/ETA → cart, pricing, offers and coupons → checkout and payment → dispatch → live tracking → delivery → refund/guarantee.
>
> **Out of scope:** the vendor app UI (see `02_VENDOR_APP_SYSTEMS.md`), though this prompt defines the **dispatch engine**, which the vendor app consumes. Referral is also out of scope (hooks only).

---

## U0. Customer Journey (target behaviour)

```
Install → Phone number → OTP sent ──┐
                                    ├─ (parallel) Request location permission → resolve coordinates
OTP verified → session issued ──────┘
          │
          ▼
Serviceability Resolver (U2) ── runs as soon as coordinates arrive, before OTP completes if possible
          │   → ServiceabilityState + candidate stores + ServableCatalog warm-up (U3)
          ▼
Face Scan (U4) → SkinProfile
          ▼
Recommendation Engine (U5) → curated routine, filtered/annotated by ServableCatalog
          ▼
Home: personalised rail + "Delivery in ~N min" ETA (U6) + offers (U8)
          ▼
Cart → Pricing + Offers + Coupons (U7, U8) → Checkout (U9: prepaid or COD)
          ▼
Dispatch Engine (U10): broadcast to ranked stores → first accept locks → pack timer → rider assignment
          ▼
Live Tracking (U11): status timeline + map + live ETA
          ▼
Delivered → Rate → (optional) Guarantee / Refund claim (U12)
```

**Latency goal:** by the time the user finishes OTP entry, serviceability and the servable catalog should already be resolved. Both should be visible on the first home render with no extra spinner.

---

## U1. Auth & Session (extend what exists)

- Phone + OTP login. OTPs are hashed, with a TTL (default 5 min), resend cooldown, max-attempt lockout, and per-IP/device rate limits. Support Android SMS Retriever / OTP autofill.
- Issue access + refresh tokens. Bind the refresh token to the device ID.
- **Fire location resolution in parallel with OTP.** The client requests location permission right after the phone number is submitted, and sends coordinates to `POST /v1/geo/resolve` with a pre-auth session token. The server starts U2/U3 immediately and caches the result against that pre-auth session. On OTP success the cached result is attached to the user.
- Location permission denied → manual address / pincode entry → geocode → same pipeline.
- Persist `LocationConsent`. Re-resolve on app foreground if the device moved more than `geo.reResolveDistanceM` (default 300 m), and whenever the user switches delivery address.

---

## U2. Serviceability Resolver

**Input:** `lat, lng` (or address). **Output:**

```json
{
  "state": "QC_AVAILABLE | QC_STORES_OFFLINE | QC_NOT_SERVICEABLE",
  "fulfilmentModes": ["QUICK_COMMERCE", "ECOMMERCE"],
  "candidateStoreIds": ["..."],      // server-side only, never sent to client
  "h3Cell": "...",
  "etaQuote": { ... },               // from U6 when QC_AVAILABLE
  "message": { "title": "...", "body": "..." },
  "resolvedAt": "..."
}
```

**Algorithm:**
1. Geo query: stores with `status=ACTIVE` whose coverage contains the point. Use `ST_DWithin(store.geo, point, store.serviceRadiusM)`, or `ST_Contains(zonePolygon, point)` when a polygon is defined.
2. Partition: `onlineStores` (`isOnline=true` AND heartbeat fresher than `store.heartbeatStaleSec` AND inside operating hours AND not suspended by VQS) vs. `offlineStores`.
3. State:
   - `onlineStores ≥ 1` → **`QC_AVAILABLE`**. Quick commerce is on; e-commerce is also offered for items not in the servable catalog.
   - `onlineStores = 0` and `offlineStores ≥ 1` → **`QC_STORES_OFFLINE`**. Copy: *"Our nearby Glow stores are closed right now. Please try again later, or order with standard delivery."* If known, show the next opening time ("Opens at 9:00 AM").
   - no stores at all → **`QC_NOT_SERVICEABLE`**. Copy: *"Express delivery isn't available at your location yet. You can still order with standard delivery."* Offer "Notify me when Glow arrives" and capture demand (`DemandSignal(h3Cell, userId)`). This data drives where you recruit new dark stores.
4. Cache by `h3Cell` for `serviceability.cacheTtlSec` (default 60 s). Invalidate on `store.online_changed`, `store.zone_changed` and `vendor.tier_changed` (suspension).
5. Never return vendor identity. `candidateStoreIds` stays server-side and is stored in the session/cache.

---

## U3. Servable Catalog & Availability Rendering

**Goal:** only recommend and sell what can actually be delivered. Show products that are temporarily unavailable in **greyscale** with a reason.

- `ServableCatalog(location)` = for each SKU, `availableQty = Σ (onHand − reserved)` across `onlineStores` in the candidate set whose **projected ETA ≤ `eta.qcMaxMinutes`**, after excluding batches with `expiryDate − today < inventory.minShelfLifeDays` (default 90).
- Per-SKU **availability state** returned on every product card, PDP, recommendation and cart line:

| State | Condition | UI |
|---|---|---|
| `AVAILABLE_QC` | availableQty ≥ requested qty | Full colour, "Arrives in ~N min" |
| `LOW_STOCK_QC` | 0 < availableQty < `inventory.lowStockThreshold` | Full colour, "Only N left" |
| `AVAILABLE_LATER` | 0 in online stores, but in stock at an offline store opening later, or `nextRestockAt` set | **Greyscale**, "Available from tomorrow" / "Available at 9 AM". CTA: "Notify me". |
| `ECOM_ONLY` | not in QC stock, but sold via e-commerce | Full colour, "Delivered in 2–4 days" |
| `UNAVAILABLE` | none of the above | **Greyscale**, "Currently unavailable" |

- Store this as a Redis hash per `h3Cell`. Rebuild incrementally on `inventory.updated` and `store.online_changed`, and fully on a schedule as a safety net.
- **Inventory changes after display:** re-validate on add-to-cart and at checkout. If a line becomes unavailable, show an inline diff ("1 item is no longer available for express delivery — switch to standard delivery or remove").
- Stock reservation happens **at broadcast acceptance** (U10), not at cart time. Checkout performs a final availability check across candidate stores.

---

## U4. Face Scan → SkinProfile (integrate with the existing scan)

- Explicit consent screen before the camera opens, with a separate consent for "store my photo" vs. "analyse and discard". Default: analyse and discard the image after `skin.imageRetentionDays`, unless the user opts in to progress tracking.
- Capture guidance on the client: face-in-frame, lighting and blur checks. Reject low-quality captures with a retry hint.
- Output `SkinProfile`: `skinType` (oily/dry/combination/normal), `sensitivity` (low/med/high), scores 0–100 for `hydration, texture, tone, clarity` (plus any other markers the model supports), and `concerns[]` with `severity` (0–1), e.g. `ACNE_BREAKOUTS, ENLARGED_PORES, DULLNESS, DEHYDRATION, HYPERPIGMENTATION, UNEVEN_TONE, FINE_LINES, OILINESS, REDNESS`.
- **Short questionnaire** (optional, ≤5 taps) to enrich the profile: known allergies/ingredients to avoid, pregnancy/breastfeeding (to exclude retinoids etc.), current routine, budget band, fragrance preference. Persist it as `SkinPreferences`.
- Version every profile with `modelVersion`. Recommendations always reference the profile version they were computed from.
- Emit `skin.scan_completed`.

---

## U5. Recommendation Engine (curated, availability-aware)

Build a **deterministic, explainable, rules + scoring** engine first (v1). Design it so a learned ranker (v2) can replace the scoring stage later without changing the API.

### Pipeline

1. **Concern → need mapping (knowledge base, admin-editable).**
   `concern → [{ingredient/attribute, efficacyWeight}]`, e.g. `DEHYDRATION → hyaluronic acid 1.0, glycerin 0.7, ceramides 0.8`; `HYPERPIGMENTATION → niacinamide 0.9, vitamin C 0.9, alpha-arbutin 0.8, SPF 1.0`; `ACNE_BREAKOUTS → salicylic acid 1.0, niacinamide 0.7, benzoyl peroxide 0.8`.
2. **Candidate generation.** Products whose `attributes.concerns ∩ profile.concerns ≠ ∅` OR whose actives match mapped ingredients, plus mandatory routine-staple categories (cleanser, moisturiser, sunscreen).
3. **Hard filters (exclude):**
   - Contraindications vs. profile and questionnaire: high sensitivity → exclude actives above configured % thresholds (e.g. AHA > 10%, retinol > 0.5%); pregnancy flag → exclude retinoids and other flagged actives; user-declared allergens; fragrance if the user opted out.
   - Skin-type mismatch (e.g. heavy occlusives for oily skin).
   - Product status inactive.
   - Products the user claimed a guarantee refund on as "didn't suit" (and, configurably, products with the same key active).
4. **Scoring (per candidate):**
   ```
   score = w1·ConcernMatch      (Σ over concerns: severity × efficacyWeight of matched actives)
         + w2·SkinTypeFit
         + w3·QualitySignal     (rating, review count, Bayesian-smoothed; refund rate as negative)
         + w4·PriceFit          (vs. budget band)
         + w5·Availability      (AVAILABLE_QC=1, LOW_STOCK=0.9, ECOM_ONLY=0.5, AVAILABLE_LATER=0.3, UNAVAILABLE=0)
         + w6·Personal          (past purchases/repeat, brand affinity)
         + w7·MarginTiebreak    (capped at ≤5% of total score; must never override concern match)
   ```
   All `w*` live in config. Log component scores for every recommendation so you can debug and tune.
5. **Routine assembly.** Build an ordered routine: `CLEANSE → TREAT (serum) → MOISTURISE → PROTECT (SPF, AM)`, with optional `EXFOLIATE`, `EYE`, `LIP`, `BODY`, `MAKEUP`. Choose one hero product per step, then 1–2 alternates per step (at least one at a lower price point).
   - **Interaction rules:** don't pair retinoids with AHA/BHA in the same routine time; vitamin C goes AM, retinoid PM; never recommend more than `reco.maxStrongActives` strong actives at once. On conflict, split into AM/PM or drop the lower-scored product.
   - **Diversity:** max `reco.maxPerBrand` products per brand in one routine.
6. **Availability policy.** Prefer `AVAILABLE_QC` products for the hero slot. If the best-scored product is not QC-available, keep it as the hero only if `score ≥ bestQcAlt × (1 + reco.availabilityToleranceRatio)`. Otherwise promote the QC alternate and show the unavailable one in greyscale under "Also great for you".
7. **Explanations.** Each product gets a one-line reason generated from the score components, e.g. *"Picked for your hydration score (42/100): contains hyaluronic acid + ceramides."* Never use medical or disease language.
8. **Bundle.** Offer "Add full routine" with a routine bundle price via U8 Offers.

### Feedback loop
Log impressions, clicks, add-to-cart, purchase, repeat purchase, and **guarantee claims tagged "didn't suit"** (a strong negative signal). Recompute `QualitySignal` nightly. Keep the event schema ready for a v2 learning-to-rank model.

### API
`GET /v1/recommendations?profileId=&addressId=` → `{ routine: [{step, hero, alternates[], reason, availability}], alsoGreat[], bundleOffer?, profileVersion, recoVersion }`. Cache per `(profileVersion, h3Cell, catalogVersion)`.

### Sponsored placements (brand-funded)
Brands may pay for **clearly labelled "Sponsored"** slots on home and category rails only. **Never inject sponsored products into the face-scan routine.** Recommendation integrity is the core of the product.

---

## U6. ETA Engine (pre-order quote and live tracking)

### Components (each modelled separately; learn the parameters from history)
```
ETA = T_accept + T_pack + max(0, T_riderToStore − (T_accept + T_pack)) + T_handover + T_lastMile + buffer
```
- `T_accept`: p50 accept latency for the chosen store (rolling 7-day), default 30 s.
- `T_pack`: `packBase + packPerItem × itemCount`, per store (rolling p50); defaults 4 min + 30 s/item.
- `T_riderToStore`: nearest available rider → store travel time via `RoutingProvider`, or zone average rider-assignment time if rider positions are unknown.
- `T_handover`: default 1 min.
- `T_lastMile`: store → customer travel time with a time-of-day traffic factor.
- `buffer`: `eta.bufferMinutes` (default 3) + p80 error correction from calibration.

### Pre-order quote (home, PDP, cart)
- `etaQuote = min over onlineStores holding the cart (or top recommended items)`. Round **up** to the nearest 5 min for display: "Delivery in **25–30 min**".
- If `etaQuote > eta.qcMaxMinutes` (default 45) → treat as not QC-serviceable for this cart and offer e-commerce.
- Cache per `h3Cell` for 60 s. Recompute on store online/offline changes and rider supply changes.
- Persist `promisedEtaAt` on the order at placement. That is the promise; measure ETA error against it.

### Live ETA (tracking)
- Recompute on every order state transition and every rider location ping (throttled to one recompute per `eta.liveRecomputeSec`, default 15 s).
- **Display smoothing:** the displayed ETA must not jump around. Clamp each update to a change of at most ±`eta.maxJumpMinutes`, unless the state actually changes. Avoid showing "1 min" for long; switch to "Arriving now".
- If projected delivery exceeds the promise by more than `eta.delayNotifyMinutes`, send a proactive delay notification. Optionally auto-issue a delay compensation coupon (config-driven, via U8).

### Calibration
Log `(component, predicted, actual)` for every order. Produce a nightly job that updates per-store and per-zone parameters and reports ETA p50/p90 absolute error and **on-time-rate vs. promise**.

---

## U7. Pricing Engine

- `unitPrice = SKU.sellingPricePaise` (Glow-set, enforced ≤ MRP). Show the MRP strike-through and the saving.
- Cart price breakdown (server-computed, returned as line items, never computed on the client):
  `itemsTotal (MRP)`, `itemsDiscount (MRP − selling)`, `offerDiscount`, `couponDiscount`, `deliveryFee`, `smallCartFee` (if subtotal < `pricing.smallCartThreshold`), `handlingFee`, `codFee` (if configured), `total`, `youSaved`.
- Delivery fee rules are config: free above `pricing.freeDeliveryThreshold`; fee tables per zone, per fulfilment mode, and optionally per distance or surge (rain/peak).
- **Quote lock:** checkout returns a `priceQuoteId` valid for `pricing.quoteTtlSec` (default 300 s). Order placement must reference a valid quote. If the price changed, re-quote and show the diff.
- Allocate discounts **pro-rata to order lines** at placement (needed for partial refunds, GST and economics).

---

## U8. Offers & Coupons

**Offers** apply automatically (no code). **Coupons** need a code or an explicit "Apply" action. One engine handles both: `PromotionEngine.evaluate(cart, user, context) → applicable[], best combination, ineligible[] with reasons`.

### Promotion model
```
Promotion {
  id, kind: OFFER|COUPON, code?, title, description, terms,
  benefit: PERCENT(pct, maxCapPaise) | FLAT(paise) | FREE_DELIVERY | BOGO(buyQty, getQty, skuScope) |
           BUNDLE_PRICE(skuSet, pricePaise) | FREE_GIFT(skuId) | CASHBACK(walletPaise, creditAfter=DELIVERED+returnWindow),
  scope: { skus[], products[], brands[], categories[], excludeSkus[] },
  eligibility: { minCartPaise, firstOrderOnly, userSegments[], newUserWithinDays, paymentMethods[], fulfilmentModes[], zones[], hasCompletedFaceScan, platforms[] },
  limits: { totalRedemptions, perUserRedemptions, budgetPaise, perDayRedemptions },
  validity: { startsAt, endsAt, daysOfWeek[], hours[] },
  stacking: { group, stackableWith[], priority },
  funding: { platformPct, brandPct, vendorPct, brandId?, vendorId? },   // must sum to 100
  allowNegativeCm: bool,
  status: DRAFT|ACTIVE|PAUSED|EXHAUSTED|EXPIRED
}
```

### Rules
- **Stacking:** at most one coupon, plus any auto-offers that are `stackableWith` it. Default: one item-level offer per line + one cart-level coupon + free delivery.
- **Best-price selection:** when several auto-offers conflict, pick the combination that maximises customer savings within guardrails. Use a deterministic tie-break on `priority`.
- **Atomic redemption:** reserve usage (`CouponRedemption status=RESERVED`) at order placement, `CONFIRMED` on payment capture or COD placement, `RELEASED` on payment failure or cancellation before dispatch. Enforce `totalRedemptions`, `perUserRedemptions` and `budgetPaise` atomically (conditional update or Redis counter + DB reconciliation).
- **Economics guardrail:** call `economics.projectCM1` (shared §7). Refuse or cap a promotion if CM1 drops below threshold, unless `allowNegativeCm` is set and budget remains.
- **Abuse controls:** a first-order coupon is bound to **phone + device fingerprint + payment instrument + address**. One "first order" per household/device. Rate-limit code attempts. Flag users with abnormal coupon-to-order ratios.
- **Refund interaction:** on partial refund, claw back the coupon value pro-rata. If an order falls below `minCartPaise` after a return, recompute per the T&C.
- **UX:** an "Offers for you" sheet listing applicable promotions, plus ineligible ones with the reason ("Add ₹120 more to unlock"). Show automatic best-coupon suggestions.
- **Product-led promotions to support:** face-scan completion reward, "complete your routine" bundle price, first-order discount, free delivery above threshold, brand-funded launches, delay compensation coupons (issued by U6), and guarantee-goodwill coupons (issued by U12).
- **Ledger:** a discount posts against the funder's account (`platform_promo_expense`, `brand_receivable`, `vendor_payable` reduction).

---

## U9. Checkout & Payments

- `POST /v1/orders` takes `{priceQuoteId, addressId, paymentMethod, couponCode?, Idempotency-Key}`.
- Final server-side checks: serviceability still `QC_AVAILABLE` (else offer e-commerce), stock across candidate stores, quote valid, coupon still valid, COD eligibility.
- **Prepaid:** create a gateway order → client SDK → verify the signature server-side **and** via webhook. Order → `PLACED` only on `payment.captured`. Handle the "payment captured but app killed" case via webhook. Reconcile with a job for payments stuck in `PENDING`.
- **COD:** allowed if `user.codEligible` AND `total ≤ cod.maxOrderPaise` AND `riskScore < cod.maxRisk`. Default: new users capped lower; users with failed-delivery/refusal history lose COD. The rider collects cash or UPI-on-delivery (prefer a dynamic UPI QR). Cash reconciliation follows the rider settlement flow.
- **Cancellation:** the customer can cancel free until `ACCEPTED`. After that, cancellation is allowed until `PICKED_UP` with a configurable fee. Not allowed after pickup. Prepaid cancellations auto-refund to source via U12 rails.
- Generate the tax invoice via the `InvoiceIssuer` abstraction (see shared §9.3).

---

## U10. Dispatch Engine (Order → Store → Rider)

This engine lives in the backend. The vendor app consumes it (`02_VENDOR_APP_SYSTEMS.md`).

### Store eligibility for an order
A store is eligible if it is online, heartbeat-fresh, inside operating hours, not suspended, holds **all lines** in sellable stock (shelf-life rule applied), and its projected ETA ≤ `eta.qcMaxMinutes`.
- If no single store holds the full cart: configurable `dispatch.splitPolicy = NONE | ASK_CUSTOMER | AUTO_SPLIT`. The v1 default is `NONE`: unavailable lines move to e-commerce, and the customer was already informed at checkout.

### Ranking (dispatch priority)
```
dispatchScore = a·normalisedVQS + b·(1 − normalisedDistanceOrETA) + c·stockDepth + d·fairnessBoost − e·currentLoad
```
- `fairnessBoost` gives new vendors in their probation window guaranteed exposure, and spreads volume so that one store doesn't take everything.
- `currentLoad` = orders in `ACCEPTED|PACKING` at that store.
- Paid priority boost (from the vendor program) can only add a **bounded** bonus, and only for stores at tier ≥ `dispatch.minTierForBoost`.

### Broadcast protocol (wave-based "first-accept-wins")
1. Wave 1: send to the top `dispatch.wave1Size` stores (default 2) by `dispatchScore`. Open an `AcceptWindow` of `dispatch.acceptWindowSec` (default **60 s**).
2. Delivery to each store: high-priority push + realtime channel event + an in-app ringing alarm. Track `delivered`, `seen` and `responded` timestamps.
3. **Accept** = atomic CAS: `UPDATE orders SET status='ACCEPTED', store_id=$s WHERE id=$o AND status='BROADCASTING'`. Exactly one winner. On success:
   - reserve inventory atomically at that store;
   - push `order.broadcast_closed` to every other store in the wave so their UI removes the order instantly ("Accepted by another store" shown only in the vendor app; the customer sees nothing);
   - start the **PackSLA timer**: `dispatch.packSlaBaseSec` (300) + `dispatch.packSlaPerItemSec` × items, capped at `dispatch.packSlaMaxSec` (600);
   - trigger rider assignment (below).
4. **Reject** (with `reasonCode`: `OUT_OF_STOCK | BUSY | CLOSING | OTHER`) or **timeout**: record a `BroadcastResponse`. When all stores in the wave have responded or timed out, open the next wave (next N stores, optionally expanded radius `dispatch.expandRadiusM`), up to `dispatch.maxWaves` (default 3).
5. **Exhausted:** order → `UNFULFILLABLE`. Prepaid: ask the customer (push + in-app) to *convert to standard delivery* or *cancel with instant refund*. Auto-cancel + refund if there is no response in `dispatch.unfulfillableDecisionSec`. COD: cancel and notify. Always alert ops.
6. **Post-accept failure** (vendor cancels, or reports a stock-out on a line): re-broadcast excluding that store. Record a penalty event (vendor app prompt). For a partial stock-out, ask the customer to (a) continue without the item (with an auto partial refund) or (b) wait for re-dispatch.
7. All timers are **durable delayed jobs**. A reaper job sweeps orders stuck past `state timeout × 1.5` and escalates.

### Rider assignment
- **Just-in-time dispatch:** request a rider at `ACCEPTED + max(0, T_pack − T_riderToStore − dispatch.riderEarlySec)` so the rider arrives about when the order is packed. Fall back to immediate request if rider supply in the zone is low.
- `RiderProvider.requestPickup(order, store, customer)` → `DeliveryTask`. In-house fleet: nearest idle rider by ETA, offer with an accept window, cascade to the next rider. 3PL: call the partner API and map their webhooks to our states.
- **PickupOTP:** generated per task, shown in the vendor app and entered by the rider (or the reverse, per config) to move to `PICKED_UP`. Packed items are verified against the pick list.
- **DeliveryOTP:** shown to the customer in the app and SMS. The rider enters it to mark `DELIVERED`. Allow OTP-less delivery only with photo proof plus geofence and ops override (logged).
- Rider location pings feed U6 live ETA and U11 tracking.

---

## U11. Live Order Tracking

- Realtime subscription `orders/{id}` streams `{customerStatus, timeline[], eta, rider{firstName, photo, vehicle, maskedPhone}, riderLocation?, storeArea}`.
- **Customer-facing timeline** (mapping from internal states):
  1. *Order placed* (PLACED / BROADCASTING)
  2. *Order confirmed — packing your products* (ACCEPTED / PACKING) with a progress indicator
  3. *Packed and ready* (PACKED)
  4. *Delivery partner on the way to the Glow store* (RIDER_ASSIGNED)
  5. *Picked up — on the way to you* (PICKED_UP), map with live rider marker
  6. *Arriving in N min* / *Arriving now* (ARRIVING, rider within `tracking.arrivingRadiusM`)
  7. *Delivered* (DELIVERED)
- Show the store pin only as "Glow Store, <area>". Rider phone is masked or bridged via a call-masking provider.
- Push notifications on key transitions (respect quiet hours for non-critical ones).
- After delivery: rate order, products and delivery (feeds VQS and recommendations). Show "How to use your routine" content.

---

## U12. Refund & Skin Satisfaction Guarantee System

Two distinct flows share one `Refund` ledger pipeline.

### A. Operational refunds (automatic, no claim needed)
Triggers: cancellation before pickup, unfulfillable order, partial stock-out, failed delivery that is not the customer's fault, wrong/damaged/expired item reported at delivery or within `refund.damageReportHours` (default 48 h) with photo. These are **auto-approved** within policy. **Liability attribution:** wrong, expired or damaged-in-packing items are charged to the store (feeds vendor penalties). Damage in transit is charged to logistics.

### B. Skin Satisfaction Guarantee (claim-based)
- **Eligibility (config, see shared §9.2):** within `guarantee.windowDays` of delivery; product flagged `guaranteeEligible`; `guarantee.minRemainingPct` product remaining (if enforced); max `guarantee.maxClaimsPerUserPerYear` and `guarantee.maxClaimValuePerUserPerYearPaise`; one claim per SKU per user.
- **Claim flow:** select order line → reason (`IRRITATION | BREAKOUT | NO_VISIBLE_RESULT | TEXTURE_OR_SMELL | OTHER`) → photos of the product (and optionally of skin, with separate consent) → guided questionnaire (usage frequency, routine) → submit.
- **Decisioning:**
  - `riskScore` from claim history, account age, orders vs. claims, device/address reuse across accounts, and claim velocity.
  - Low risk + under the auto-approve value limit → **auto-approve**.
  - Otherwise → **skin advisor review queue** in admin (SLA `guarantee.reviewSlaHours`). The advisor can approve, reject with a reason, request info, or offer an **exchange** (alternative product from the recommendation engine, excluding the failed active).
  - Pickup: schedule a free return pickup if the policy requires product return (config per category). Inspection is recorded.
- **Refund rails:** refund to source (UPI: instant to 4 h; cards: 3–5 business days; net banking: 2–4 business days). COD orders are refunded to UPI against the verified phone within 24 h, or to the Glow wallet if the customer chooses (optionally with a bonus).
- **Cost attribution:** default `guarantee` refunds are **platform-borne** (marketing/guarantee expense), recoverable from the brand where a brand agreement exists. They are not charged to the vendor unless the root cause is the vendor's (wrong, expired or tampered product).
- **Learning:** every approved "didn't suit" claim writes a negative signal for that `(user, product, actives)` in U5, and aggregates into the product's refund rate (QualitySignal). Products whose refund rate exceeds `guarantee.productAlertRate` are flagged to the category team.

### Refund state machine
`REQUESTED → (AUTO_APPROVED | UNDER_REVIEW → APPROVED | REJECTED | INFO_REQUESTED) → (PICKUP_SCHEDULED → PICKED_UP → INSPECTED)? → REFUND_INITIATED → REFUNDED | REFUND_FAILED (retry/escalate)`

Every refund: idempotent gateway call, ledger entries (reverse revenue, coupon claw-back, liability posting), customer notification at each step, and an entry in the order P&L.

---

## U13. Notifications (customer)

Event → template map, multi-channel (push, SMS fallback for critical states, WhatsApp if integrated), localised (English + Telugu ready), quiet hours, per-user preferences. Critical messages, which always send: OTP, order confirmed, picked up, delivery OTP, delayed, cancelled, refund status.

---

## U14. Acceptance Criteria (must pass before shipping)

- [ ] With location granted, `serviceability` resolves before OTP verification completes in ≥90% of sessions (p90 < 800 ms server time).
- [ ] With 0 online stores, the app never offers QC. It shows the correct message and an e-commerce path.
- [ ] Recommendations never include contraindicated products for the profile (property-based tests over generated profiles).
- [ ] Unavailable products render greyscale with the correct reason. Checkout never accepts an unavailable QC line.
- [ ] 100 concurrent vendor accepts on one order → exactly one `ACCEPTED`, and the others receive `broadcast_closed`.
- [ ] Coupon with `totalRedemptions=1` under 50 concurrent checkouts → exactly one redemption.
- [ ] Accept window, pack SLA and wave escalation still fire after a full process restart.
- [ ] Every money movement has balanced ledger entries. A nightly reconciliation against the gateway shows zero unexplained deltas.
- [ ] No customer-facing API response contains vendor identity fields (contract test).
- [ ] ETA on-time rate and p90 error dashboards are live. The promised ETA is persisted on every order.
- [ ] Guarantee claims enforce every configured limit. Auto-approval only below the configured value and risk thresholds.
