# GLOW — Shared Platform Context (prepend to every build prompt)

> **How to use:** Paste this file first, then paste **either** `01_USER_APP_SYSTEMS.md` **or** `02_VENDOR_APP_SYSTEMS.md` (not both, unless the task crosses both apps). This file defines the domain, shared services, invariants and engineering rules that both apps depend on. The app prompts assume you have read it.

---

## 0. Role & Operating Mode

You are a **staff-level backend + mobile systems engineer** joining the Glow engineering team. Glow already has a partially built backend and frontend. Your job is to **design and implement the missing business systems** described in the app prompts, inside the existing codebase, to production quality.

Operate in this order. Do not skip steps.

1. **Discovery (read-only).** Audit the existing repository before writing code. Produce a short `SYSTEM_AUDIT.md` covering: language/framework, database(s), ORM and migration tool, auth/OTP implementation, payment gateway integration, push/notification provider, maps/geocoding provider, realtime transport (WebSocket/SSE/FCM), job queue/scheduler, existing entities that overlap with this spec, existing tests and CI. **Map every system in this spec to one of: `EXISTS` / `PARTIAL` / `MISSING`.**
2. **Plan.** For each `PARTIAL`/`MISSING` system, write an implementation plan: schema changes (as migrations), service/module boundaries, API contracts, events emitted and consumed, background jobs, config keys, test plan. Record non-obvious choices as short ADRs in `docs/adr/`.
3. **Ask before you assume** on anything listed in §9 *Open Decisions* or anything that changes money movement, legal or customer-facing promises. For everything else, pick the conventional default, state it, and proceed.
4. **Build incrementally.** One system per change set, each with migrations, code, tests, and updated API docs. Never leave the main branch broken.
5. **Adapt, don't replace.** Use the stack, patterns and naming already in the codebase. The stack suggestions in this document are **defaults for gaps only**. Do not introduce a new framework, ORM or database when an existing one can do the job.

---

## 1. Business Summary

**Glow (GLOW VAI, glowvai.in)** is an AI-led **beauty and skincare quick-commerce** platform launched in **Vijayawada, Andhra Pradesh**, with Visakhapatnam next.

- A customer installs the app, logs in with **phone + OTP**, grants **location**, and takes a **selfie face scan**. The scan scores skin markers (hydration, texture, tone, clarity) and derives concerns.
- Glow **recommends a curated routine** of skincare and cosmetics products (multi-brand) matched to the scan **and** to what can actually be delivered to that customer right now.
- The customer orders in-app (prepaid or cash on delivery). The order is fulfilled in **~30 minutes** from the nearest **"dark store"**.
- **Dark stores are partner vendors** (independent retail or pharmacy stores onboarded by Glow). The customer never sees vendor identity; to the customer every store is "a Glow store". Two vendors are live in Vijayawada today.
- **Glow fixes the selling price.** Vendors supply stock and fulfil orders. They do not set customer prices.
- A **delivery partner (rider)** collects the packed order from the dark store, verified by OTP, and delivers it.
- Where no dark store serves the location, the customer can still order via **standard e-commerce shipping**.
- **Skin Satisfaction Guarantee:** if a product doesn't suit the customer's skin, Glow refunds it (see the user app prompt for policy and abuse controls).

### Actors

| Actor | Surface | Notes |
|---|---|---|
| Customer | User app (mobile) | Phone-OTP auth. Never sees vendor identity. |
| Vendor / Dark-store owner | Vendor app (mobile/tablet) | KYC-onboarded partner. Receives order broadcasts. |
| Rider / Delivery partner | Rider app **or** 3PL integration | Own fleet or third-party. Abstract behind an interface. |
| Glow Ops / Admin | Admin console (web) | KYC approval, refunds, disputes, config, penalties, payouts. |
| Brand / Supplier | (future) | Can fund offers and sponsored placements. |

---

## 2. Glossary (use these exact terms in code, events and docs)

| Term | Definition |
|---|---|
| `Vendor` / `DarkStore` | A partner store. One vendor may own more than one store; model `Vendor 1—N Store`. |
| `Store.isOnline` | Vendor-controlled availability toggle. |
| `ServiceabilityZone` | Geospatial coverage of a store: radius or polygon, plus H3 cells. |
| `ServiceabilityState` | `QC_AVAILABLE` \| `QC_STORES_OFFLINE` \| `QC_NOT_SERVICEABLE` (falls back to e-commerce). |
| `FulfilmentMode` | `QUICK_COMMERCE` \| `ECOMMERCE`. |
| `MasterCatalog` / `Product` / `SKU` | Glow-owned catalog. Vendors map inventory to SKUs; they cannot create SKUs. |
| `StoreInventory` | `(storeId, skuId) → onHand, reserved, batch, expiry, updatedAt`. |
| `ServableCatalog` | SKUs deliverable to a given location within the QC SLA right now. |
| `Broadcast` | Offer of an order to a ranked set of eligible stores. |
| `Wave` | One round of a broadcast to a subset of stores, ordered by score. |
| `AcceptWindow` | Time a vendor has to accept a broadcast (default 60 s). |
| `PackSLA` | Time from accept to `PACKED` (default 5–10 min, scaled by item count). |
| `PickupOTP` / `DeliveryOTP` | Handover codes: store→rider and rider→customer. |
| `ETA` | Estimated time of arrival. Quoted pre-order (home/PDP/cart) and live (tracking). |
| `VQS` | Vendor Quality Score (0–100). Drives dispatch priority, incentives and penalties. |
| `Ledger` | Double-entry money record. All money movement goes through it. |
| `Paise` | Integer minor unit of INR. **All money is stored and computed in paise.** |

---

## 3. Platform Invariants (non-negotiable)

1. **Money.** Integer paise only. No floats. Rounding is explicit and documented (round half-up at line level, then sum). Every rupee that moves (charge, refund, payout, penalty, incentive, coupon subsidy) writes **balanced double-entry ledger lines**.
2. **Idempotency.** Every mutating API that a client or webhook can retry takes an `Idempotency-Key`. Payment, refund and payout calls to external providers are idempotent with stored provider references.
3. **Explicit state machines.** `Order`, `Broadcast`, `Payment`, `Refund`, `VendorKYC`, `Payout` and `Penalty` are finite state machines with a transition table in code. Reject illegal transitions. Persist every transition to an append-only `*_events` / audit table with `actor`, `reason` and `timestamp`.
4. **Concurrency.** "First vendor to accept wins" uses an **atomic compare-and-set**: a conditional DB update `WHERE status='BROADCASTING'` or a Redis `SET NX` lock with DB as source of truth. Inventory reservation is atomic. Coupon usage limits are atomic.
5. **Config over constants.** Every threshold in this spec (timers, radii, scores, limits, percentages) is a **runtime config key**, not a hard-coded literal. It is versioned and editable from admin, with a sane default. Defaults in this document are starting points.
6. **Event-driven side effects.** Domain events are published via an **outbox pattern** (written in the same DB transaction, relayed by a worker). Consumers are idempotent. Notifications, ETA recompute, analytics and VQS updates consume events. They are never called inline inside the money or state transaction.
7. **Time.** Store UTC. Render IST (`Asia/Kolkata`). Business days, cut-offs and "tomorrow" use IST.
8. **Vendor anonymity.** Customer-facing payloads **never** include vendor legal name, phone, GSTIN or store owner identity. Customers see "Glow Store" + area name only. Enforce this in serializers/DTOs, with a test. Legal invoicing exceptions are in §9.
9. **Glow owns price.** Customer price = `Product.sellingPrice` (Glow-set, ≤ MRP), minus applicable offers and coupons. No vendor input can alter it.
10. **Auditability.** Every admin action, config change, KYC decision, penalty, refund approval and manual ledger adjustment is attributable to a user and is immutable.
11. **Privacy.** Face images and derived skin data are **sensitive personal data** under India's **DPDP Act, 2023**. Collect explicit, granular consent. Store images in private, encrypted object storage with short-lived signed URLs. Support deletion on request. Never use face images for any purpose not consented to. Never log them.
12. **No medical claims.** Skin analysis is cosmetic guidance, not diagnosis. Copy and recommendation explanations must not claim to treat disease.

---

## 4. Reference Architecture (defaults for gaps only; prefer what exists)

- **Shape:** modular monolith with clear module boundaries (`identity`, `geo`, `catalog`, `inventory`, `skin`, `reco`, `pricing`, `promotions`, `cart`, `orders`, `dispatch`, `logistics`, `eta`, `payments`, `refunds`, `ledger`, `vendor`, `vendor-performance`, `payouts`, `notifications`, `admin`, `analytics`). Modules talk via service interfaces and events, not by reading each other's tables.
- **Primary DB:** PostgreSQL + **PostGIS**, for geo queries (`ST_DWithin`, polygons). Optionally index coverage with **Uber H3** (resolution 8 or 9) for cache keys.
- **Cache / locks / timers:** Redis, for the servable-catalog cache, ETA cache, accept locks, rate limits, and short-lived timers via sorted sets or delayed jobs.
- **Jobs / delayed execution:** the existing queue, or a durable delayed-job system (BullMQ, Sidekiq, Celery, Temporal…). **Accept-window and pack-SLA expiries must survive process restarts.** Don't use in-memory `setTimeout`.
- **Realtime:** WebSocket/SSE channels for order tracking and vendor order inbox, plus **FCM/APNs high-priority push** as the wake-up path. The vendor broadcast must ring even if the app is backgrounded.
- **Routing/ETA:** a distance-matrix provider (Google Distance Matrix / Mapbox / self-hosted OSRM) behind a `RoutingProvider` interface, with a haversine × road-factor fallback.
- **Payments:** the existing gateway (e.g. Razorpay/Cashfree) behind a `PaymentProvider` interface. Webhooks are verified by signature and processed idempotently.
- **Logistics:** `RiderProvider` interface with implementations `InHouseFleet` and `ThirdPartyLogistics` (3PL), selectable per zone by config.

---

## 5. Core Data Model (minimum; extend existing tables where they exist)

```
User(id, phone, name, createdAt, codEligible, riskScore, referralCode, ...)
UserAddress(id, userId, label, geo POINT, line1, landmark, pincode, h3, isDefault)
LocationConsent(userId, grantedAt, precision)
SkinProfile(id, userId, scanId, skinType, sensitivity, scores{hydration,texture,tone,clarity,...}, concerns[{code,severity}], modelVersion, createdAt)
FaceScan(id, userId, imageRef (private), consentId, status, deletedAt)

Vendor(id, legalName, pan, gstin, kycStatus, agreementVersion, tier, vqs, status)
Store(id, vendorId, name, geo POINT, address, shopNumber, operatingHours, isOnline, lastHeartbeatAt, serviceRadiusM, zonePolygon, status)
VendorBankAccount(id, vendorId, accountNoEnc, ifsc, holderName, pennyDropStatus)
VendorDocument(id, vendorId, type, fileRef, status, reviewerId)

Brand(id, name) ; Product(id, brandId, name, category, step(CLEANSE|TREAT|MOISTURISE|PROTECT|...), attributes{ingredients[], actives[{name,pct}], skinTypes[], concerns[], contraindications[], amPm, fragranceFree, ...}, mrpPaise, sellingPricePaise, images, status)
SKU(id, productId, variant, ean, mrpPaise, sellingPricePaise, transferPricePaise)
StoreInventory(storeId, skuId, onHand, reserved, batchNo, expiryDate, updatedAt, nextRestockAt)

Cart, CartItem
Order(id, userId, addressId, mode, status, storeId?, riderId?, subtotalPaise, discountPaise, deliveryFeePaise, totalPaise, paymentMethod, promisedEtaAt, placedAt, ...)
OrderItem(id, orderId, skuId, qty, unitPricePaise, mrpPaise, offerId?, couponAllocPaise, fulfilledQty)
OrderEvent(orderId, fromStatus, toStatus, actor, reason, at, payload)
Broadcast(id, orderId, wave, storeIds[], openedAt, closesAt, status, acceptedStoreId?)
BroadcastResponse(broadcastId, storeId, response(ACCEPT|REJECT|TIMEOUT), reasonCode, at, latencyMs)
DeliveryTask(id, orderId, provider, riderId, status, pickupOtpHash, deliveryOtpHash, timestamps...)

Payment, Refund, RefundClaim (guarantee), Coupon, CouponRedemption, Offer, OfferApplication
LedgerAccount, LedgerEntry(txnId, accountId, debitPaise, creditPaise, refType, refId)
VendorMetricDaily(storeId, date, broadcasts, accepts, rejects, timeouts, cancelsAfterAccept, avgAcceptSec, avgPackSec, packSlaBreaches, stockouts, refundsAttributed, onlineMinutes, ...)
VendorScoreSnapshot(storeId, at, vqs, tier, components{...})
Penalty, Incentive, Payout, PayoutLine
ConfigEntry(key, value, version, updatedBy, updatedAt)
```

---

## 6. Order Lifecycle (shared by both apps)

```
CREATED ──(prepaid: payment captured | COD: risk-approved)──► PLACED
PLACED ──► BROADCASTING ──(vendor accepts)──► ACCEPTED ──► PACKING ──► PACKED
                         └─(all waves exhausted)──► UNFULFILLABLE ──► (convert to ECOMMERCE w/ consent | CANCELLED + auto-refund)
ACCEPTED/PACKING ──(vendor cancels / stock-out)──► REBROADCASTING (excludes that store) ──► ACCEPTED ...
RIDER: SEARCHING ──► RIDER_ASSIGNED ──► RIDER_AT_STORE ──(PickupOTP ok)──► PICKED_UP ──► ARRIVING ──(DeliveryOTP ok)──► DELIVERED
Any pre-PICKED_UP state ──(customer cancel within window)──► CANCELLED
DELIVERED ──► (RETURN/GUARANTEE flow, see user app prompt)
```

Customer-facing status labels are a separate mapping, e.g. *Order confirmed → Packing your products → Packed → Rider on the way to store → Picked up → Arriving in N min → Delivered*. Never expose `BROADCASTING` or vendor-related wording.

### Shared domain events (outbox)
`user.location_resolved`, `serviceability.changed`, `skin.scan_completed`, `inventory.updated`, `store.online_changed`, `order.placed`, `order.broadcast_opened`, `order.broadcast_response`, `order.accepted`, `order.unfulfillable`, `order.packed`, `delivery.rider_assigned`, `delivery.picked_up`, `delivery.location_ping`, `order.delivered`, `order.cancelled`, `payment.captured`, `payment.failed`, `refund.requested`, `refund.completed`, `coupon.redeemed`, `vendor.kyc_status_changed`, `vendor.penalty_applied`, `vendor.tier_changed`, `payout.settled`.

---

## 7. Unit Economics Engine (shared; both apps feed it)

Build an **order-level P&L** computed on `order.delivered` and finalised after the return window closes. Persist it as `OrderEconomics`.

```
GMV                    = Σ(unitSellingPrice × qty)
− Platform-funded discount (offers + coupons funded by Glow)
− Vendor-funded discount  (recovered from vendor payout)
− Brand-funded discount   (receivable from brand)
+ Delivery fee + Small-cart fee + Handling fee (customer-paid)
= Net Revenue Collected

Glow Gross Margin      = Net Revenue Collected − Vendor Payable (Σ transferPrice × qty − vendor-funded discount)
− Rider / 3PL cost
− Payment gateway fee (prepaid %) | COD handling cost
− Packaging cost
− Refund & guarantee provision (expected cost, from rolling refund rate per category)
− Customer support cost allocation (config)
= Contribution Margin 1 (CM1)
− Marketing / CAC allocation (first-order coupons, referral payouts)
= Contribution Margin 2 (CM2)
```

Requirements:
- Every input is sourced from the ledger or config, never re-derived from UI values.
- **Guardrails:** the promotions engine must call `economics.projectCM1(cart)` and refuse or cap a discount that pushes projected CM1 below `econ.minCm1Paise` (config), unless the promotion is flagged `allowNegativeCm` (e.g. a first-order acquisition offer) and is within its budget.
- Admin dashboard: CM1/CM2 per order, per day, per store, per category, per zone, per acquisition cohort; AOV; discount % of GMV; refund rate; rider cost per order; orders per rider-hour.

---

## 8. Engineering Standards

- **API:** versioned REST (`/v1/...`) or the existing style. Document with OpenAPI. Use consistent error envelopes with machine-readable `code`. Use cursor pagination.
- **AuthZ:** role-scoped (`customer`, `vendor_owner`, `vendor_staff`, `rider`, `ops_agent`, `ops_admin`, `finance`). A vendor can only read or modify its own stores, orders and payouts. Enforce at the query layer and test it.
- **Testing:** unit tests for pure logic (scoring, pricing, eligibility, state transitions), integration tests against a real Postgres + PostGIS, and concurrency tests for accept-race, coupon limits and inventory reservation (N parallel requests, exactly one winner). Use deterministic clock injection for all timers.
- **Observability:** structured logs with `orderId`/`storeId`/`userId` correlation, metrics (broadcast→accept latency, accept rate, pack time, ETA error p50/p90, serviceability hit rate, refund rate), and alerts on SLA breaches and stuck states (a reaper job finds orders stuck in any state beyond its timeout).
- **Feature flags** for every new system. Roll out to the Vijayawada zone first.
- **Security:** encrypt bank details and PAN at rest. Store OTPs hashed with TTL and attempt limits. Rate-limit OTP and coupon endpoints. Verify signatures on webhooks. Never log PII or secrets.
- **Deliverables per system:** migrations, code, tests, OpenAPI, event schema, config keys with defaults, admin controls, and a short README in the module.

---

## 9. Open Decisions — ask the founders before implementing (do not guess)

1. **Delivery promise:** the brief says **30 minutes**; glowvai.in currently says **"about 15 minutes"**. Implement as config `eta.qcPromiseMinutes` (default **30**), and flag that site copy must match.
2. **Guarantee window:** the brief says **refund even after ~1 month of use**; the published returns policy says **14 days** and **≥50% product remaining**. Implement as config (`guarantee.windowDays`, `guarantee.minRemainingPct`) and confirm the final policy before launch, because customer-facing terms must match the system.
3. **Seller-of-record and invoicing:** if vendors are the legal sellers (marketplace model), GST invoices and the Consumer Protection (E-Commerce) Rules, 2020 may require seller details on the invoice or order page. If Glow buys and resells (inventory model), Glow invoices. This decides who issues the tax invoice, TCS/TDS handling, and how much "vendor anonymity" is legally allowed. **Get legal/CA confirmation.** Build invoicing behind an `InvoiceIssuer` abstraction so either model works.
4. **Rider model:** in-house fleet, 3PL, or hybrid per zone.
5. **Vendor commercial model:** transfer price per SKU vs. commission % on selling price, and settlement cycle (T+1 / T+7).
6. **COD policy:** order value cap, eligibility (new vs. returning users), and whether COD is allowed for e-commerce orders.
7. **Referral system:** out of scope for these prompts (to be specified later), but keep `User.referralCode`, attribution fields and a `referral.*` event namespace.
