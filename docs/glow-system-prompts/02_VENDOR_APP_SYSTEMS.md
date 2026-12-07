# GLOW — Vendor (Dark Store) App: Systems Build Prompt

> **Prerequisite:** read `00_SHARED_PLATFORM_CONTEXT.md` first. Its invariants, glossary, data model, order lifecycle and engineering standards apply here and are not repeated.
>
> **Scope:** every backend system and vendor-app behaviour for **partner dark stores**: onboarding/KYC → catalog and inventory → online toggle → order inbox (accept/pack/handover) → performance scoring (VQS) → tiers, incentives, penalties and blacklisting → vendor-funded offers and paid boosts → payouts and statements → analytics.
>
> **Contract with the user app:** the **Dispatch Engine** (broadcast waves, first-accept-wins CAS, pack SLA, rider assignment) is defined in `01_USER_APP_SYSTEMS.md` §U10. This app is its client. **Do not fork that logic.** Consume its events and APIs.

---

## V0. Principles

1. **Vendors are fulfilment partners, not sellers to the customer.** They never see customer phone numbers or full addresses. They see order ID, items, and pick/pack info only. Customer name is first name or initials at most.
2. **Glow fixes the price.** Vendors cannot edit selling price or MRP. Vendor economics come from the **transfer price / commission** model (shared §9.5), plus incentives, minus penalties.
3. **Reliability is the product.** A 30-minute promise depends on vendors accepting within 60 s and packing within 5–10 min. Every vendor-facing system exists to make good vendors win more orders and unreliable vendors receive fewer, or none.
4. **Transparent and fair.** Every score, penalty and payout deduction is explainable in the app, line by line. Vendors can appeal.

---

## V1. Onboarding & KYC (4-section flow)

Vendors self-onboard in the app. They can save a draft and resume. Ops approves in the admin console.

### Section 1: Business Identity
- Owner name, mobile (OTP-verified), email.
- Legal business name, business type (proprietorship/partnership/LLP/Pvt Ltd).
- **PAN** (format check `[A-Z]{5}[0-9]{4}[A-Z]` + name-match verification via a KYC provider if integrated).
- **GSTIN** (format + checksum validation; fetch legal name, address and status from the GST verification API if integrated; must be `Active`; PAN in GSTIN must match the PAN above).
- Upload: PAN card, GST certificate, owner ID.

### Section 2: Store & Location
- Store display name (internal), **shop number**, full address, pincode.
- **Map pin** (drag-to-adjust). Store the geo `POINT`. Warn if the pin is more than `onboarding.pinAddressMismatchM` from the geocoded address.
- **Establishment date**, store size, number of staff, storefront and interior photos (geo-tagged and timestamped where possible).
- Operating hours per weekday, plus holiday calendar.
- Optional licences (trade licence, shop & establishment certificate; drug licence if it is a pharmacy).
- Ops sets the service radius / zone polygon. The vendor does not.

### Section 3: Bank & Payouts
- Account holder name, account number (entered twice), IFSC (validated against the IFSC directory), cancelled cheque/passbook upload.
- **Penny-drop verification** via the payout provider. Name-match score against the PAN/legal name. Payouts are blocked until it passes.
- Encrypt at rest. Show only the last 4 digits after save. Changing the bank account requires OTP + re-verification + a 24 h payout hold (anti-takeover).

### Section 4: Inventory Setup
- Map stock to **Glow's master catalog only**: search by name/brand, or **scan EAN barcode** with the camera. Unmatched barcodes → "Request SKU" queue for the catalog team. Vendors cannot create live SKUs.
- For each mapped SKU: on-hand qty, batch number, **expiry date** (mandatory; reject if shelf life < `inventory.minShelfLifeDays`).
- Bulk import via CSV template (EAN, qty, batch, expiry) with row-level validation errors.
- Minimum catalog depth to go live: at least `onboarding.minLiveSkus` SKUs, covering the core routine categories (cleanser, moisturiser, sunscreen).

### Agreement & activation
- Show the partner agreement (versioned) and e-accept (record IP, device, timestamp, version). It covers pricing rules, SLAs, the VQS/penalty policy, payout terms, data handling, and customer-anonymity obligations.
- **KYC state machine:**
  `DRAFT → SUBMITTED → UNDER_REVIEW → (NEEDS_INFO → SUBMITTED) | APPROVED | REJECTED`
  `APPROVED → TRAINING (in-app checklist + test order) → ACTIVE (probation) → ACTIVE`
  `ACTIVE ↔ SUSPENDED → BLACKLISTED (terminal)`
- Admin console: a review queue with document viewer, per-field approve/reject with reasons, a verification-results panel, and a full audit trail.
- **Test order:** a mandatory simulated broadcast and pack flow before the store can go online. It teaches the 60 s accept and the pick/pack/OTP flow.

---

## V2. Store Availability (Online Toggle)

- A big, unambiguous **Online / Offline toggle** on the home screen.
- **Going online is blocked** if KYC is not `ACTIVE`, the store is suspended, inventory was not confirmed in the last `inventory.freshnessHours` (default 24 h; prompt "Confirm today's stock"), the time is outside operating hours (warn and allow override with a reason, per config), or the device has notifications disabled or battery optimisation blocking alerts (show a fix-it guide).
- **Heartbeat:** the app sends a heartbeat every `store.heartbeatSec` (default 30 s) while online. If the server sees no heartbeat for `store.heartbeatStaleSec` (default 120 s), the store is treated as offline for dispatch and the vendor gets a push ("You appear offline").
- **Auto-offline:** after `dispatch.autoOfflineMissedCount` consecutive broadcast timeouts (default 3), set `isOnline=false`, notify the vendor, and record a VQS event. This prevents silent dead stores from slowing down every order.
- **Scheduled auto-online/offline** per operating hours (optional, vendor-controlled).
- Every toggle emits `store.online_changed`, which invalidates the serviceability, servable-catalog and ETA caches (user app U2/U3/U6). Track `onlineMinutes` per day for VQS and incentives.

---

## V3. Inventory Management

- Real-time `StoreInventory` with `onHand`, `reserved` and `sellable = onHand − reserved − expiredOrNearExpiry`.
- **Reservation** happens atomically when the store wins an accept (user app U10). Reserved stock is converted to a deduction at `PICKED_UP` and released on cancellation.
- Vendor actions: adjust stock (reason codes: `RECEIVED | DAMAGED | EXPIRED | CORRECTION | SOLD_OFFLINE`), add batch, mark SKU temporarily unavailable, and set `nextRestockAt` (powers the user app's "Available from tomorrow" greyscale state).
- **Daily stock confirmation** (one tap per low-confidence SKU, prioritised by sales velocity). This is required to stay online.
- **Alerts:** low stock (below `inventory.lowStockThreshold` or below velocity-based days-of-cover), near-expiry (`inventory.nearExpiryDays`), and **stock-out rate** warnings (a stock-out after accept is penalised).
- **Demand insights:** "Top SKUs requested in your area that you don't stock". This is fed by servable-catalog misses and `DemandSignal`, and helps vendors stock what sells.
- Every change emits `inventory.updated` (debounced per store, ≤1 event/sec) and writes an append-only `InventoryMovement` audit.

---

## V4. Order Inbox (Accept → Pack → Handover)

### Incoming order (broadcast)
- Full-screen takeover with a **looping ringtone and vibration**, even from background or lock screen (high-priority FCM data message + foreground service on Android + a full-screen intent). A visible **60-second countdown ring** (server-authoritative `closesAt`, so the client clock doesn't matter).
- Shows: item list with qty, images and bin hints; order value **at transfer price** (what the vendor earns); expected pack SLA; and an estimate of rider arrival.
- Actions: **Accept** or **Reject** (reason required: `OUT_OF_STOCK(sku) | BUSY | CLOSING | OTHER`).
- After accept: success haptic. If another store won the race, show "This order was accepted by another store" and close instantly on `order.broadcast_closed`.
- Accept is idempotent (a double tap must not error) and gets a server response within 300 ms p95.

### Packing
- **Pick list** with a per-item checkbox, plus **scan-to-verify** (scan each EAN). A mismatched scan blocks completion. This reduces wrong-item refunds, which count against VQS.
- Batch/expiry capture at pick (FEFO, first-expiry-first-out, suggested).
- **Pack SLA timer** (server-authoritative) shown prominently, amber at 70% and red at 100%.
- **Can't fulfil a line after accept?** "Report item unavailable" → the user app U10 handles customer choice/re-dispatch, and a `STOCKOUT_AFTER_ACCEPT` VQS event is recorded.
- Mark **Packed** → photo of the sealed bag (optional, per config) → order shows the **PickupOTP** (or an OTP input field, per handover config) and the rider's status/ETA to the store.

### Handover
- Rider arrives → OTP verification → `PICKED_UP`. Record the handover timestamp. If the rider is late beyond `logistics.riderLateSec`, the vendor can flag it; that delay is **not** counted against VQS pack time.

### Order history
Filter by state and date. Line-level earnings, refund/adjustment flags with reason, and dispute button.

### Multi-device & staff
`vendor_owner` and `vendor_staff` roles. Staff can accept and pack. Only the owner sees payouts and bank details and can change settings. Any device of the store receives broadcasts. The first accept wins (the same CAS applies inside a store).

---

## V5. Vendor Performance System — VQS (Vendor Quality Score)

### Metrics (computed from events; rolling windows 7d / 28d; nightly + near-real-time for critical ones)

| Metric | Definition | Direction |
|---|---|---|
| Acceptance rate | accepts / broadcasts received while online | ↑ |
| Missed rate | timeouts / broadcasts | ↓ |
| Accept latency | p50 seconds broadcast → accept | ↓ |
| Cancel-after-accept rate | vendor cancels + stock-outs after accept / accepts | ↓ (heavy weight) |
| Pack SLA adherence | % packed within PackSLA | ↑ |
| Pack time | p50 accept → packed | ↓ |
| Order accuracy | 1 − (wrong/missing/expired item claims attributed to store / delivered) | ↑ (heavy weight) |
| Customer-attributed refund rate | refunds with store liability / delivered | ↓ |
| Availability | online minutes during operating hours / scheduled minutes | ↑ |
| Inventory accuracy | 1 − (stock-outs on SKUs marked in-stock / accepts) | ↑ |
| Ratings | Bayesian-smoothed packaging/accuracy rating from customers | ↑ |

### Score
```
VQS = 100 × Σ wᵢ · normalise(metricᵢ)        (weights in config; sum = 1)
```
Use **Bayesian smoothing** toward a prior for low-volume stores, so 1 bad order out of 2 does not destroy a new vendor. Snapshot daily to `VendorScoreSnapshot` with the component breakdown.

### Tiers (config thresholds; evaluated daily, hysteresis to avoid flapping)

| Tier | VQS | Dispatch effect | Commercial effect |
|---|---|---|---|
| **Platinum** | ≥ 90 | Highest `dispatchScore` weight, first wave always | Lowest commission / highest transfer margin, eligible for bonuses and paid boost |
| **Gold** | 80–89 | Strong priority | Standard + bonus eligibility |
| **Silver** | 65–79 | Normal | Standard |
| **Watch** | 50–64 | Reduced priority, smaller share of waves | Improvement plan shown in app |
| **Probation-Restricted** | < 50 | Last wave only, or capped orders/day | No incentives; ops review |
| **Suspended** | ops/auto action | Excluded from dispatch | Payout held for open disputes only |
| **Blacklisted** | ops action (terminal) | Permanently removed | Final settlement after dispute window |

### New-vendor rule (the "first 3 orders" requirement)
- **Probation window:** first `vqs.probationDays` (default 14) **or** first `vqs.probationOrders` (default 20) accepts, whichever is later.
- During probation the store gets **guaranteed exposure** (`fairnessBoost` in user app U10) so it receives real broadcasts.
- **Engagement check:** if a store has received ≥ `vqs.minBroadcastsForCheck` (default 10) broadcasts and accepted **fewer than 3** within the first `vqs.engagementCheckDays` (default 7) days → status `ENGAGEMENT_REVIEW`. Dispatch priority drops to minimum, ops gets a task to call the vendor, and the vendor sees an in-app banner explaining why. If there is still no improvement after `vqs.engagementGraceDays` → auto-suspend from dispatch (reversible by ops).
- Apply the same "ignoring orders" detection to established stores via **missed rate** + **auto-offline** count.

---

## V6. Penalty System

A rules-driven penalty engine. Every penalty is an event with evidence, an amount (if monetary), and an appeal path.

### Violation catalogue (all amounts and thresholds are config)

| Code | Trigger | Default consequence |
|---|---|---|
| `MISSED_BROADCAST` | timeout while online | VQS only; auto-offline at N consecutive |
| `CANCEL_AFTER_ACCEPT` | vendor cancels an accepted order | VQS hit + fee `penalty.cancelAfterAcceptPaise` |
| `STOCKOUT_AFTER_ACCEPT` | line unavailable after accept | VQS hit + fee per line |
| `PACK_SLA_BREACH` | packed after SLA (excluding rider-caused delays) | VQS; fee only beyond `penalty.packSlaGraceSec` |
| `WRONG_ITEM` / `MISSING_ITEM` | verified customer claim | Full cost of refund/replacement + redelivery cost charged to store + VQS |
| `EXPIRED_OR_NEAR_EXPIRY` | delivered below shelf-life rule | Refund cost + fee + VQS (severe) |
| `TAMPERED_OR_COUNTERFEIT` | verified | **Immediate suspension** + investigation → blacklist |
| `INVENTORY_MISREPORT` | repeated stock-outs on in-stock SKUs | Escalating fee + VQS |
| `CUSTOMER_DATA_MISUSE` / `OFF_PLATFORM_CONTACT` | contacting the customer outside the platform | Suspension → blacklist |
| `PRICE_MANIPULATION` | charging customers or riders extra, or COD tampering | Suspension → blacklist |

### Escalation ladder (per rolling 28 days, per violation family)
`1st → warning (in-app + SMS)` → `2nd → monetary penalty` → `3rd → tier downgrade + reduced dispatch for X days` → `4th → suspension (ops review)` → `severe / repeated → blacklist`.
Severe codes skip straight to suspension.

### Mechanics
- Monetary penalties post to the ledger as **deductions from the next payout** (`vendor_payable` debit), never as a negative balance demand at first. If the payable can't cover it, carry it forward and cap the per-cycle deduction at `penalty.maxDeductionPctOfPayout`.
- **Appeals:** the vendor can dispute any penalty within `penalty.appealWindowDays` with a note and evidence (photos, rider-delay flag). It goes to the ops review queue. A reversal posts a reversing ledger entry and restores VQS components.
- **Attribution correctness:** never penalise the vendor for rider-caused delays, platform outages (incident flag suppresses penalties in that window), or customer-caused cancellations.
- Blacklisting records `Vendor`, PAN, GSTIN, bank account and device fingerprints so a blacklisted vendor cannot re-onboard under a new store.

---

## V7. Incentives & Growth Program

- **Volume incentives:** weekly milestone bonuses (e.g. N orders at ≥ X% acceptance), configured per zone and week, shown in the app as progress bars.
- **Quality incentives:** tier-based bonus % on transfer value for Platinum and Gold.
- **Peak-hour incentives:** extra per order during configured peak windows or rain surge, to pull vendors online.
- **Availability incentive:** bonus for ≥ Y% online time during operating hours.
- **Badges:** "Glow Preferred Store" (internal/vendor-facing only, because customers don't see vendors).
- All incentives post to the ledger (`incentive_expense` → `vendor_payable` credit), are visible line-by-line in statements, and are guarded by a monthly budget.
- Incentives must never reward behaviour that harms customers (e.g. no acceptance bonus counts orders that were later cancelled-after-accept).

---

## V8. Vendor Offers & Paid Boost (the "sponsorship" equivalent)

Customers never see vendor identity, so "sponsorship" works differently from Amazon:

### A. Vendor-funded offers
- A vendor can **propose** a discount on SKUs they stock (e.g. clear near-expiry-but-sellable stock, or push slow movers). The vendor proposes; **Glow approves** and sets the final customer-facing offer via the user app's Promotion Engine (U8) with `funding.vendorPct = 100` (or a shared split).
- The offer applies only to orders **fulfilled by that store**. The engine shows it only to users whose dispatch would route to that store. The discount is deducted from that store's payout.
- Glow can reject offers that conflict with brand pricing agreements or MRP rules.

### B. Paid dispatch boost
- Stores at tier ≥ `dispatch.minTierForBoost` (default Gold) can buy a **bounded** priority boost in dispatch ranking for a period, or pay via a reduced transfer price per boosted order.
- The boost can never lift a store above one with a materially better ETA for the customer. Cap: `dispatch.maxBoostScoreDelta`. The customer promise always comes first.
- Billing and reporting: boosted orders, spend and ROI in the vendor dashboard.

### C. Brand sponsorship (Glow-level, not vendor)
Brand-funded labelled placements are handled in the user app (§U5 Sponsored placements). They are listed here only to separate them from vendor boosts.

---

## V9. Payouts & Statements

- **Per-order vendor earning** = `Σ(transferPrice × fulfilledQty)` (or `sellingPrice × (1 − commission%)`, per the commercial model in shared §9.5) − vendor-funded discounts ± adjustments.
- **Settlement cycle:** config (`payout.cycle = T+1 | WEEKLY`), with a hold of `payout.holdDaysForRefundWindow` on a reserve %, to cover refunds attributed to the store.
- **Payout computation (per cycle):**
  ```
  Gross earnings (delivered orders, past the hold)
  + Incentives
  − Penalties (capped per cycle)
  − Store-attributed refund recoveries
  − Vendor-funded offer costs
  − Paid boost charges
  − TDS (Income Tax s.194-O) and GST TCS (s.52), if Glow is the e-commerce operator; rates in config and confirmed by the CA
  ± Carry-forward balance
  = Net payout
  ```
- Executed via the payout provider (IMPS/NEFT/UPI) with idempotency keys. State machine: `CALCULATED → APPROVED (auto if under limits, else finance) → INITIATED → PAID | FAILED (retry, then ops)`.
- **Statements:** daily and cycle statements in-app and as downloadable PDF/CSV, with line-level drill-down to orders, penalties (with appeal button) and incentives. A tax summary (TDS/TCS certificates) is available for filing.
- Nightly reconciliation of ledger ↔ payout provider ↔ bank UTR. Any mismatch alerts finance.

---

## V10. Vendor Dashboard & Analytics

- **Today:** online time, broadcasts received/accepted/missed, average accept time, average pack time, SLA %, earnings so far, current tier + VQS with a **"what's hurting your score"** breakdown and specific tips.
- **Trends:** 7/28-day charts of VQS components, orders, earnings, and penalties vs. incentives.
- **Inventory health:** stock-out rate, near-expiry value, top missing SKUs in demand, days-of-cover per top SKU.
- **Notifications:** new broadcast (critical), auto-offline, low stock, near-expiry, penalty applied, appeal decision, tier change, payout sent, KYC updates.
- Localisation: English + Telugu. Large-tap, low-literacy-friendly UI for the order inbox. Works on low-end Android devices and flaky 4G (offline queue for pack actions, retried idempotently).

---

## V11. Admin / Ops Console (vendor side)

- KYC review queue, store zone/radius editor on a map, and test-order trigger.
- Live store board: online/offline, heartbeat, current load, VQS, tier.
- Penalty and appeal queue, with manual penalty/incentive (reason required, audited).
- Suspend, reinstate and blacklist actions, with a mandatory reason and two-person approval for blacklist.
- Payout approval, holds, and the reconciliation dashboard.
- Config editor for every `vqs.*`, `penalty.*`, `dispatch.*`, `incentive.*`, `payout.*` key, with versioning and rollback.

---

## V12. Acceptance Criteria (must pass before shipping)

- [ ] A vendor cannot go online without `ACTIVE` KYC, verified bank, confirmed stock within 24 h, and working notifications.
- [ ] A broadcast rings on a locked Android device within 3 s of dispatch in ≥ 99% of test runs. The countdown is server-authoritative.
- [ ] Concurrent accepts across stores **and** across devices of one store → exactly one winner. Others close instantly.
- [ ] 3 consecutive missed broadcasts → auto-offline + notification + caches invalidated (serviceability reflects it within 5 s).
- [ ] A new store with ≥10 broadcasts and <3 accepts in 7 days enters `ENGAGEMENT_REVIEW` automatically.
- [ ] VQS is fully explainable: the app shows each component, its weight and value. Snapshots are reproducible from raw events.
- [ ] Penalties are never applied for rider-caused delays or flagged platform incidents (tests cover both).
- [ ] Every penalty, incentive, offer cost and payout line ties to balanced ledger entries. Payout = statement total to the paisa.
- [ ] Vendor APIs never expose customer phone, full address or other vendors' data (authZ tests).
- [ ] Blacklisted PAN/GSTIN/bank/device cannot complete onboarding again.
- [ ] Price fields are read-only for vendors at the API layer. Vendor-proposed offers require Glow approval before going live.
